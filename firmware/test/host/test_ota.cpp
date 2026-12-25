#include <algorithm>
#include <array>
#include <cstdint>
#include <cstring>
#include <string>

#include <gmock/gmock.h>
#include <gtest/gtest.h>

#include "board/revision.h"
#include "ota/logic.h"

using ota::TrialGuard;
using ota::VersionCheck;
using ::testing::HasSubstr;

namespace {

// The start of an ESP image: magic byte, app description magic at 32, version at 48 (as in the
// real climasense.bin, checked when this was written).
std::array<uint8_t, ota::kImageHeadBytes> image_head(const char *version)
{
    std::array<uint8_t, ota::kImageHeadBytes> head{};
    head[0] = 0xE9;
    const uint32_t magic = 0xABCD5432u;
    std::memcpy(head.data() + 32, &magic, 4);  // little-endian on the PC as on the chip
    std::memcpy(head.data() + ota::kImageVersionOffset, version, std::min<std::size_t>(std::strlen(version), 32));
    std::memcpy(head.data() + ota::kImageProjectOffset, "climasense", 10);
    return head;
}

std::array<uint8_t, ota::kImageHeadBytes> marked_head(const ota::BoardMarker &marker)
{
    auto head = image_head("0.20.0+1a2b3c4");
    std::memcpy(head.data() + ota::kImageMarkerOffset, &marker, sizeof(marker));
    return head;
}

constexpr uint32_t kRev1 = board::revision_bit(board::Revision::R1_0);
constexpr uint32_t kRev2 = board::revision_bit(board::Revision::R2_0);

}  // namespace

TEST(OtaVersion, ParsesThreeNumbers)
{
    EXPECT_EQ(ota::parse_version("0.1.0"), (ota::Version{0, 1, 0}));
    EXPECT_EQ(ota::parse_version("v1.2.3"), (ota::Version{1, 2, 3}));
    EXPECT_EQ(ota::parse_version("10.20.300"), (ota::Version{10, 20, 300}));
    EXPECT_EQ(ota::parse_version("0.2.0+1a2b3c4"), (ota::Version{0, 2, 0}));  // a release
    for (const char *bad : {"", "1", "1.2", "1.2.3.4", "1..3", "a.b.c", "1.2.3-dirty", " 1.2.3", "53ccfc3",
                            "main-1a2b3c4", "main-1a2b3c4-dirty", "1.2.3+", "unknown"}) {
        EXPECT_FALSE(ota::parse_version(bad)) << bad;
    }
}

TEST(OtaVersion, ComparesNumericallyNotAlphabetically)
{
    EXPECT_EQ(ota::check_version("0.9.0", "0.10.0"), VersionCheck::Newer);
    EXPECT_EQ(ota::check_version("1.2.3", "1.2.3"), VersionCheck::Same);
    EXPECT_EQ(ota::check_version("1.2.3", "1.2.2"), VersionCheck::Older);
    EXPECT_EQ(ota::check_version("1.2.3", "dev-build"), VersionCheck::Unknown);
    EXPECT_EQ(ota::check_version("53ccfc3", "0.1.0"), VersionCheck::Newer);  // running one not comparable
}

TEST(OtaVersion, ReleasesCompareByNumberAndBranchBuildsAreNotComparable)
{
    EXPECT_EQ(ota::check_version("0.2.0+1a2b3c4", "0.2.0+9f8e7d6"), VersionCheck::Same);   // hash ignored
    EXPECT_EQ(ota::check_version("0.2.0+1a2b3c4", "0.3.0+0000000"), VersionCheck::Newer);
    EXPECT_EQ(ota::check_version("0.3.0+0000000", "0.2.0+1a2b3c4"), VersionCheck::Older);
    EXPECT_EQ(ota::check_version("0.2.0+1a2b3c4", "main-1a2b3c4"), VersionCheck::Unknown);  // needs force
    EXPECT_EQ(ota::check_version("main-1a2b3c4-dirty", "0.2.0+1a2b3c4"), VersionCheck::Newer);
}

TEST(OtaVersion, OnlyNewerGoesWithoutForce)
{
    EXPECT_TRUE(ota::allowed(VersionCheck::Newer, false));
    EXPECT_FALSE(ota::allowed(VersionCheck::Same, false));  // a retained command would loop
    EXPECT_FALSE(ota::allowed(VersionCheck::Older, false));
    EXPECT_FALSE(ota::allowed(VersionCheck::Unknown, false));
    EXPECT_TRUE(ota::allowed(VersionCheck::Same, true));
    EXPECT_TRUE(ota::allowed(VersionCheck::Older, true));
}

// --- The decision on an image --------------------------------------------------------------------

using ota::Decision;

TEST(OtaDecision, SameVersionIsCurrentUnlessForced)
{
    EXPECT_EQ(ota::decide("0.10.0+1a2b3c4", "0.10.0+1a2b3c4", false, "0.9.0", ""), Decision::Current);
    EXPECT_EQ(ota::decide("0.10.0+1a2b3c4", "0.10.0+9f8e7d6", false, "0.9.0", ""), Decision::Current);  // hash
    EXPECT_EQ(ota::decide("0.10.0+1a2b3c4", "0.10.0+1a2b3c4", true, "0.9.0", ""), Decision::Install);
    // Exactly the same development build is current as well; another one needs force.
    EXPECT_EQ(ota::decide("main-1a2b3c4", "main-1a2b3c4", false, "", ""), Decision::Current);
    EXPECT_EQ(ota::decide("main-1a2b3c4", "main-9f8e7d6", false, "", ""), Decision::NotComparable);
    EXPECT_EQ(ota::decide("main-1a2b3c4", "main-9f8e7d6", true, "", ""), Decision::Install);
}

TEST(OtaDecision, NewerOlderAndFloorAsBefore)
{
    EXPECT_EQ(ota::decide("0.10.0+1a2b3c4", "0.11.0+2b3c4d5", false, "0.9.0", ""), Decision::Install);
    EXPECT_EQ(ota::decide("0.10.0+1a2b3c4", "0.9.5+2b3c4d5", false, "0.9.0", ""), Decision::Older);
    EXPECT_EQ(ota::decide("0.10.0+1a2b3c4", "0.9.5+2b3c4d5", true, "0.9.0", ""), Decision::Install);
    EXPECT_EQ(ota::decide("0.10.0+1a2b3c4", "0.8.1+2b3c4d5", true, "0.9.0", ""), Decision::BelowFloor);
    EXPECT_EQ(ota::decide("0.10.0+1a2b3c4", "main-2b3c4d5", false, "0.9.0", ""), Decision::NotComparable);
}

TEST(OtaDecision, BranchBuildTakesAReleaseAsNewer)
{
    // A board running a local build has no version to compare: a release counts as newer.
    EXPECT_EQ(ota::decide("main-1a2b3c4-dirty", "0.10.0+2b3c4d5", false, "0.9.0", ""), Decision::Install);
    EXPECT_EQ(ota::decide("main-1a2b3c4-dirty", "0.8.1+2b3c4d5", false, "0.9.0", ""), Decision::BelowFloor);
}

TEST(OtaDecision, VersionThatFailedItsTrialIsRefusedUnlessForced)
{
    const char *failed = "0.11.0+2b3c4d5";
    EXPECT_EQ(ota::decide("0.10.0+1a2b3c4", failed, false, "0.9.0", failed), Decision::FailedBefore);
    EXPECT_EQ(ota::decide("0.10.0+1a2b3c4", failed, true, "0.9.0", failed), Decision::Install);
    // Only exactly that version: the next one goes ahead.
    EXPECT_EQ(ota::decide("0.10.0+1a2b3c4", "0.11.1+3c4d5e6", false, "0.9.0", failed), Decision::Install);
    // A development build that failed its trial is matched as well.
    EXPECT_EQ(ota::decide("0.10.0+1a2b3c4", "main-2b3c4d5", false, "", "main-2b3c4d5"), Decision::FailedBefore);
    // The floor still holds even when forced.
    EXPECT_EQ(ota::decide("0.10.0+1a2b3c4", "0.8.1+2b3c4d5", true, "0.9.0", "0.8.1+2b3c4d5"), Decision::BelowFloor);
}

TEST(OtaDecision, Details)
{
    const char *hint = "add \"force\" to install it anyway";
    EXPECT_EQ(ota::decision_detail(Decision::Current, "0.10.0+1a2b3c4", "0.10.0+1a2b3c4", "", hint),
              "0.10.0+1a2b3c4");
    EXPECT_EQ(ota::decision_detail(Decision::FailedBefore, "0.10.0+1a2b3c4", "0.11.0+2b3c4d5", "", hint),
              "0.11.0+2b3c4d5 failed its trial before; add \"force\" to install it anyway");
    EXPECT_EQ(ota::decision_detail(Decision::Older, "0.10.0", "0.9.5", "", hint),
              "version 0.9.5 is older than 0.10.0; add \"force\" to install it anyway");
    EXPECT_EQ(ota::decision_detail(Decision::NotComparable, "0.10.0", "main-1a2b3c4", "", ""),
              "version main-1a2b3c4 is not comparable with 0.10.0");
    const std::string floor = ota::decision_detail(Decision::BelowFloor, "0.10.0", "0.8.1", "0.9.0", hint);
    EXPECT_THAT(floor, HasSubstr("not even when forced"));
    EXPECT_THAT(floor, ::testing::Not(HasSubstr(hint)));
    EXPECT_EQ(ota::decision_detail(Decision::Install, "0.10.0", "0.11.0", "", hint), "");
}

// --- A version that failed its trial ---------------------------------------------------------------

TEST(OtaFailedVersion, RememberedAtStartAfterReturning)
{
    // Back on 0.10.0 after 0.11.0 failed its trial (or crashed, or the bootloader rolled back).
    EXPECT_EQ(ota::failed_at_start("", "0.11.0+2b3c4d5", "0.10.0+1a2b3c4", false), "0.11.0+2b3c4d5");
    // Every later start finds the same slot again: no change.
    EXPECT_EQ(ota::failed_at_start("0.11.0+2b3c4d5", "0.11.0+2b3c4d5", "0.10.0+1a2b3c4", false), "0.11.0+2b3c4d5");
    // A newer failure replaces an older one.
    EXPECT_EQ(ota::failed_at_start("0.11.0+2b3c4d5", "0.11.1+3c4d5e6", "0.10.0+1a2b3c4", false), "0.11.1+3c4d5e6");
}

TEST(OtaFailedVersion, KeptWhileTheSlotIsOverwritten)
{
    // A later update erased the slot (its download then failed): the memory stays.
    EXPECT_EQ(ota::failed_at_start("0.11.0+2b3c4d5", "", "0.10.0+1a2b3c4", false), "0.11.0+2b3c4d5");
    EXPECT_EQ(ota::failed_at_start("0.11.0+2b3c4d5", "", "0.11.1+3c4d5e6", true), "0.11.0+2b3c4d5");
    EXPECT_EQ(ota::failed_at_start("", "", "0.10.0+1a2b3c4", false), "");
}

TEST(OtaFailedVersion, ForgottenWhenItRunsConfirmed)
{
    // Flashed over USB: it runs, not on trial.
    EXPECT_EQ(ota::failed_at_start("0.11.0+2b3c4d5", "", "0.11.0+2b3c4d5", false), "");
    // On trial it has not shown anything yet.
    EXPECT_EQ(ota::failed_at_start("0.11.0+2b3c4d5", "", "0.11.0+2b3c4d5", true), "0.11.0+2b3c4d5");
}

TEST(OtaFailedVersion, ForgottenWhenInstalledWithForce)
{
    EXPECT_EQ(ota::failed_after_install("0.11.0+2b3c4d5", "0.11.0+2b3c4d5"), "");
    // Another version installed: remembered until that one is confirmed.
    EXPECT_EQ(ota::failed_after_install("0.11.0+2b3c4d5", "0.11.1+3c4d5e6"), "0.11.0+2b3c4d5");
    EXPECT_EQ(ota::failed_after_confirm(), "");
}

TEST(OtaFailedVersion, RetainedCommandAfterAFailedTrial)
{
    // The whole story: a retained command for 0.11.0, which fails its trial on this board.
    std::string failed = ota::failed_at_start("", "0.11.0+2b3c4d5", "0.10.0+1a2b3c4", false);
    const auto retained = ota::parse_update_command("https://host/climasense-0.11.0.bin", true);
    ASSERT_TRUE(retained);
    EXPECT_EQ(ota::decide("0.10.0+1a2b3c4", "0.11.0+2b3c4d5", retained->force, "0.9.0", failed),
              Decision::FailedBefore);
    // Forced by hand (a live command): installed, and forgotten.
    const auto live = ota::parse_update_command("https://host/climasense-0.11.0.bin force");
    ASSERT_TRUE(live);
    EXPECT_EQ(ota::decide("0.10.0+1a2b3c4", "0.11.0+2b3c4d5", live->force, "0.9.0", failed), Decision::Install);
    failed = ota::failed_after_install(failed, "0.11.0+2b3c4d5");
    EXPECT_EQ(failed, "");
    // After its restart into it, the retained command finds it current.
    EXPECT_EQ(ota::decide("0.11.0+2b3c4d5", "0.11.0+2b3c4d5", retained->force, "0.9.0", failed), Decision::Current);
}

TEST(OtaCommand, UrlAndOptionalForce)
{
    auto c = ota::parse_update_command("http://192.168.1.5:8000/climasense.bin");
    ASSERT_TRUE(c);
    EXPECT_EQ(c->url, "http://192.168.1.5:8000/climasense.bin");
    EXPECT_FALSE(c->force);

    c = ota::parse_update_command("  https://nas.local/fw/climasense.bin   force\n");
    ASSERT_TRUE(c);
    EXPECT_EQ(c->url, "https://nas.local/fw/climasense.bin");
    EXPECT_TRUE(c->force);
}

TEST(OtaCommand, ForceInARetainedCommandIsIgnored)
{
    auto c = ota::parse_update_command("https://nas.local/fw/climasense.bin force", true);
    ASSERT_TRUE(c);
    EXPECT_FALSE(c->force);
    EXPECT_TRUE(c->force_ignored);

    c = ota::parse_update_command("https://nas.local/fw/climasense.bin", true);
    ASSERT_TRUE(c);
    EXPECT_FALSE(c->force);
    EXPECT_FALSE(c->force_ignored);

    c = ota::parse_update_command("https://nas.local/fw/climasense.bin force", false);
    ASSERT_TRUE(c);
    EXPECT_TRUE(c->force);
    EXPECT_FALSE(c->force_ignored);

    EXPECT_FALSE(ota::parse_update_command("https://nas.local/fw/climasense.bin now", true));
}

TEST(OtaCommand, RejectsAnythingElse)
{
    for (const char *bad : {"", "climasense.bin", "ftp://host/fw.bin", "http://", "https://", "http://host/a.bin now",
                            "http://host/a\tb.bin", "http://host/a.bin force extra"}) {
        EXPECT_FALSE(ota::parse_update_command(bad)) << bad;
    }
}

TEST(OtaImage, ReadsTheVersion)
{
    EXPECT_EQ(ota::image_version(image_head("0.2.0")), "0.2.0");
    // A version filling all 32 bytes, without NUL.
    EXPECT_EQ(ota::image_version(image_head("12345678901234567890123456789012")), "12345678901234567890123456789012");
}

TEST(OtaImage, RejectsWhatIsNotAnEspImage)
{
    auto head = image_head("0.2.0");
    head[0] = 0x7F;  // e.g. an ELF file
    EXPECT_FALSE(ota::image_version(head));
    head = image_head("0.2.0");
    head[33] = 0;  // app description magic broken
    EXPECT_FALSE(ota::image_version(head));
    const auto full = image_head("0.2.0");
    EXPECT_FALSE(ota::image_version(std::span<const uint8_t>(full.data(), full.size() - 1)));  // too short
}

TEST(OtaFit, ThisFirmwareFitsBothRevisions)
{
    const auto head = marked_head(ota::board_marker(board::kSupportedBoards));
    EXPECT_EQ(ota::image_fit(head, "climasense", kRev1), ota::Fit::Fits);
    EXPECT_EQ(ota::image_fit(head, "climasense", kRev2), ota::Fit::Fits);
}

TEST(OtaFit, RefusesAnImageForAnotherBoard)
{
    const auto rev2_only = marked_head(ota::board_marker(kRev2));
    EXPECT_EQ(ota::image_fit(rev2_only, "climasense", kRev1), ota::Fit::OtherBoard);
    EXPECT_EQ(ota::image_fit(rev2_only, "climasense", kRev2), ota::Fit::Fits);
    const auto later = marked_head(ota::board_marker(1U << 3));
    EXPECT_EQ(ota::image_fit(later, "climasense", kRev1), ota::Fit::OtherBoard);
    EXPECT_EQ(ota::image_fit(later, "climasense", kRev2), ota::Fit::OtherBoard);
    // A board this firmware does not know cannot be compared; the version floor still holds.
    EXPECT_EQ(ota::image_fit(later, "climasense", 0), ota::Fit::Fits);
}

TEST(OtaFit, AnImageWithoutAMarkerFollowsTheVersionRules)
{
    EXPECT_EQ(ota::image_fit(image_head("0.19.1+1a2b3c4"), "climasense", kRev1), ota::Fit::Fits);
    auto other_data = image_head("0.19.1+1a2b3c4");
    std::fill(other_data.begin() + ota::kImageMarkerOffset, other_data.end(), uint8_t{0x5A});
    EXPECT_EQ(ota::image_fit(other_data, "climasense", kRev1), ota::Fit::Fits);
}

TEST(OtaFit, RefusesADamagedMarker)
{
    auto marker = ota::board_marker(kRev1);
    marker.inverse ^= 1;
    EXPECT_EQ(ota::image_fit(marked_head(marker), "climasense", kRev1), ota::Fit::OtherBoard);
}

TEST(OtaFit, RefusesAnotherProject)
{
    auto head = marked_head(ota::board_marker(kRev1));
    EXPECT_EQ(ota::image_fit(head, "climasens", kRev1), ota::Fit::OtherProject);
    std::memcpy(head.data() + ota::kImageProjectOffset, "blink\0\0\0\0\0", 10);
    EXPECT_EQ(ota::image_fit(head, "climasense", kRev1), ota::Fit::OtherProject);
    EXPECT_EQ(ota::image_fit(head, "climasense", 0), ota::Fit::OtherProject);
    head[0] = 0x7F;
    EXPECT_FALSE(ota::image_fit(head, "climasense", kRev1));
}

TEST(OtaFit, SaysWhy)
{
    EXPECT_EQ(ota::fit_reason(ota::Fit::Fits), "");
    EXPECT_THAT(std::string(ota::fit_reason(ota::Fit::OtherBoard)), HasSubstr("not built for this board"));
    EXPECT_THAT(std::string(ota::fit_reason(ota::Fit::OtherProject)), HasSubstr("another project"));
}

TEST(OtaTrial, AcceptsOnceHealthyAfterThreeMinutes)
{
    const TrialGuard guard;
    EXPECT_EQ(guard.check(10, true), TrialGuard::Verdict::Wait);
    EXPECT_EQ(guard.check(TrialGuard::kMinTrialS - 1, true), TrialGuard::Verdict::Wait);
    EXPECT_EQ(guard.check(TrialGuard::kMinTrialS, true), TrialGuard::Verdict::Accept);
    EXPECT_EQ(guard.check(TrialGuard::kMinTrialS, false), TrialGuard::Verdict::Wait);
}

TEST(OtaTrial, RejectsWhenNotHealthyWithinTenMinutes)
{
    const TrialGuard guard;
    EXPECT_EQ(guard.check(TrialGuard::kMaxTrialS - 1, false), TrialGuard::Verdict::Wait);
    EXPECT_EQ(guard.check(TrialGuard::kMaxTrialS, false), TrialGuard::Verdict::Reject);
    EXPECT_EQ(guard.check(TrialGuard::kMaxTrialS - 1, true), TrialGuard::Verdict::Accept);
    EXPECT_EQ(guard.check(TrialGuard::kMaxTrialS, true), TrialGuard::Verdict::Reject);
    EXPECT_EQ(guard.check(TrialGuard::kMaxTrialS + 1, true), TrialGuard::Verdict::Reject);
}

TEST(OtaTrial, HealthDependsOnWhatIsConfigured)
{
    EXPECT_TRUE(ota::trial_healthy(true, true, true, true));
    EXPECT_FALSE(ota::trial_healthy(true, false, true, true));   // broker set but not connected
    EXPECT_TRUE(ota::trial_healthy(false, false, true, true));   // no broker: Wi-Fi counts
    EXPECT_FALSE(ota::trial_healthy(false, false, true, false));
    EXPECT_TRUE(ota::trial_healthy(false, false, false, false)); // nothing configured: nothing to check
}

TEST(OtaStatus, Messages)
{
    EXPECT_EQ(ota::status_json("downloading", 40), "{\"state\":\"downloading\",\"progress\":40}");
    EXPECT_EQ(ota::status_json("refused", std::nullopt, "version \"0.1.0\" is older"),
              "{\"state\":\"refused\",\"detail\":\"version \\\"0.1.0\\\" is older\"}");
    EXPECT_THAT(ota::status_json("restarting", 100, "0.2.0"), HasSubstr("\"progress\":100"));
}

// --- The board's version floor -----------------------------------------------------------------

TEST(VersionFloor, OlderReleaseIsBelow)
{
    EXPECT_TRUE(ota::below_floor("0.8.1", "0.9.0"));
    EXPECT_TRUE(ota::below_floor("0.8.1+1a2b3c4", "0.9.0"));
    EXPECT_TRUE(ota::below_floor("v0.2.0", "0.9.0"));
}

TEST(VersionFloor, FloorAndNewerAreNot)
{
    EXPECT_FALSE(ota::below_floor("0.9.0", "0.9.0"));
    EXPECT_FALSE(ota::below_floor("0.9.0+1a2b3c4", "0.9.0"));
    EXPECT_FALSE(ota::below_floor("1.0.0", "0.9.0"));
}

TEST(VersionFloor, NoFloorHoldsNothingBack)
{
    EXPECT_FALSE(ota::below_floor("0.1.0", ""));
}

TEST(VersionFloor, DevelopmentBuildsAreLeftToTheVersionCheck)
{
    // not x.y.z: check_version() refuses it unless forced
    EXPECT_FALSE(ota::below_floor("main-1a2b3c4-dirty", "0.9.0"));
    EXPECT_EQ(ota::check_version("0.9.0", "main-1a2b3c4-dirty"), VersionCheck::Unknown);
}

TEST(VersionFloor, ReasonNamesBothVersions)
{
    const std::string why = ota::floor_reason("0.8.1", "0.9.0");
    EXPECT_THAT(why, HasSubstr("0.8.1"));
    EXPECT_THAT(why, HasSubstr("0.9.0"));
    EXPECT_THAT(why, HasSubstr("not even when forced"));
}

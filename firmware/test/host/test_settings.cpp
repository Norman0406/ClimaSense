#include <algorithm>
#include <expected>
#include <map>
#include <span>
#include <string>
#include <string_view>

#include <gtest/gtest.h>

#include "settings/device.h"
#include "settings/store.h"
#include "fake_store.h"

using settings::DeviceProblem;
using settings::DeviceSettings;
using settings::KvError;
using settings::SaveError;
namespace key = settings::key;
using test_support::FakeStore;

namespace {

net::NetSettings defaults()
{
    net::NetSettings s;
    s.ssid.set("build-network");
    s.password.set("build-password");
    s.country.set("CH");
    s.sntp_server.set("ch.pool.ntp.org");
    s.timezone.set("CET-1CEST,M3.5.0,M10.5.0/3");
    return s;
}

}  // namespace

// --- Loading -------------------------------------------------------------------------------------

TEST(SettingsStore, NothingStoredGivesTheDefaults)
{
    FakeStore store;
    const auto loaded = settings::load_net(store, defaults());
    EXPECT_EQ(loaded.stored_fields, 0);
    EXPECT_FALSE(loaded.rejected);
    EXPECT_EQ(loaded.value.ssid.view(), "build-network");
    EXPECT_EQ(loaded.value.country.view(), "CH");
}

TEST(SettingsStore, StoredFieldsTakePrecedenceOneByOne)
{
    FakeStore store;
    store.committed[key::kWifiSsid] = "portal-network";
    store.committed[key::kWifiPassword] = "portal-password";
    const auto loaded = settings::load_net(store, defaults());
    EXPECT_EQ(loaded.stored_fields, 2);
    EXPECT_EQ(loaded.value.ssid.view(), "portal-network");
    EXPECT_EQ(loaded.value.password.view(), "portal-password");
    EXPECT_EQ(loaded.value.sntp_server.view(), "ch.pool.ntp.org");  // not stored: default
}

TEST(SettingsStore, AStoredEmptyValueOverridesTheDefault)
{
    // A network cleared in the portal stays cleared, even though the build has one.
    FakeStore store;
    store.committed[key::kWifiSsid] = "";
    const auto loaded = settings::load_net(store, defaults());
    EXPECT_EQ(loaded.stored_fields, 1);
    EXPECT_TRUE(loaded.value.ssid.empty());
    EXPECT_FALSE(net::wifi_configured(loaded.value));
}

TEST(SettingsStore, InvalidStoredValuesFallBackToTheDefaults)
{
    FakeStore store;
    store.committed[key::kWifiSsid] = "portal-network";
    store.committed[key::kWifiCountry] = "ch";  // lower case: invalid
    const auto loaded = settings::load_net(store, defaults());
    EXPECT_TRUE(loaded.rejected);
    EXPECT_EQ(loaded.value.ssid.view(), "build-network");  // all defaults, not a mix
    EXPECT_EQ(loaded.value.country.view(), "CH");
}

TEST(SettingsStore, AValueTooLongForItsFieldIsRejected)
{
    FakeStore store;
    store.committed[key::kWifiSsid] = std::string(33, 'x');  // SSIDs have at most 32 bytes
    const auto loaded = settings::load_net(store, defaults());
    EXPECT_TRUE(loaded.rejected);
    EXPECT_EQ(loaded.value.ssid.view(), "build-network");
}

TEST(SettingsStore, AFailingStoreIsReportedAndDefaultsAreUsed)
{
    FakeStore store;
    store.fail_reads = true;
    const auto loaded = settings::load_net(store, defaults());
    EXPECT_TRUE(loaded.store_failed);
    EXPECT_EQ(loaded.stored_fields, 0);
    EXPECT_EQ(loaded.value.ssid.view(), "build-network");
}

// --- Saving --------------------------------------------------------------------------------------

TEST(SettingsStore, SaveWritesEveryFieldAndCommits)
{
    FakeStore store;
    net::NetSettings s = defaults();
    s.ssid.set("new-network");
    EXPECT_FALSE(settings::save_net(store, s));
    EXPECT_TRUE(store.pending.empty());
    EXPECT_EQ(store.committed.size(), 6u);
    EXPECT_EQ(store.committed[key::kWifiSsid], "new-network");
    EXPECT_EQ(store.committed[key::kWifiPowerSave], "min");

    const auto loaded = settings::load_net(store, net::NetSettings{});
    EXPECT_EQ(loaded.stored_fields, 6);
    EXPECT_EQ(loaded.value.ssid.view(), "new-network");
    EXPECT_EQ(loaded.value.timezone.view(), "CET-1CEST,M3.5.0,M10.5.0/3");
}

TEST(SettingsStore, InvalidSettingsAreNotWrittenAtAll)
{
    FakeStore store;
    net::NetSettings s = defaults();
    s.password.set("short");
    EXPECT_EQ(settings::save_net(store, s), SaveError::Invalid);
    EXPECT_EQ(store.writes, 0);
    EXPECT_TRUE(store.committed.empty());
}

TEST(SettingsStore, AFailingWriteIsReported)
{
    FakeStore store;
    store.fail_writes = true;
    EXPECT_EQ(settings::save_net(store, defaults()), SaveError::StoreFailed);
    EXPECT_TRUE(store.committed.empty());
}

TEST(SettingsStore, KeysFitNvs)
{
    for (const char *k : {key::kWifiSsid, key::kWifiPassword, key::kWifiCountry, key::kSntpServer,
                          key::kTimezone, key::kDeviceName, key::kStatusLed, key::kTagScan, key::kMqttConfig,
                          key::kWifiPowerSave, key::kScd41Mode, key::kScd41Interval, key::kSht45, key::kSgp41,
                          key::kBmp580}) {
        EXPECT_LE(std::string_view(k).size(), 15u) << k;  // NVS: 15 characters plus NUL
    }
}

// --- Device settings -----------------------------------------------------------------------------

TEST(DeviceSettings, NameRoundTripsAndDefaultsToTheId)
{
    FakeStore store;
    DeviceSettings d;
    EXPECT_EQ(settings::display_name(d, "climasense-a1b2c3"), "climasense-a1b2c3");
    d.name.set("Küche");
    EXPECT_FALSE(settings::save_device(store, d));
    const auto loaded = settings::load_device(store, DeviceSettings{});
    EXPECT_EQ(loaded.value.name.view(), "Küche");
    EXPECT_EQ(settings::display_name(loaded.value, "climasense-a1b2c3"), "Küche");
}

TEST(DeviceSettings, StatusLedIsOnByDefaultAndRoundTrips)
{
    FakeStore store;
    EXPECT_TRUE(settings::load_device(store, DeviceSettings{}).value.status_led);
    DeviceSettings d;
    d.status_led = false;
    EXPECT_FALSE(settings::save_device(store, d));
    EXPECT_EQ(store.committed["status_led"], "0");
    EXPECT_FALSE(settings::load_device(store, DeviceSettings{}).value.status_led);
    d.status_led = true;
    EXPECT_FALSE(settings::save_device(store, d));
    EXPECT_TRUE(settings::load_device(store, DeviceSettings{}).value.status_led);
}

TEST(DeviceSettings, TagScanIsOnByDefaultAndRoundTrips)
{
    FakeStore store;
    EXPECT_TRUE(settings::load_device(store, DeviceSettings{}).value.tag_scan);
    DeviceSettings d;
    d.tag_scan = false;
    EXPECT_FALSE(settings::save_device(store, d));
    EXPECT_EQ(store.committed["tag_scan"], "0");
    const auto loaded = settings::load_device(store, DeviceSettings{});
    EXPECT_FALSE(loaded.value.tag_scan);   // a saved "off" stays off under the new default
    EXPECT_TRUE(loaded.value.status_led);  // the other switch is untouched
    d.tag_scan = true;
    EXPECT_FALSE(settings::save_device(store, d));
    EXPECT_TRUE(settings::load_device(store, DeviceSettings{}).value.tag_scan);
}

TEST(DeviceSettings, TagScanOtherThanZeroOrOneRejectsTheRecord)
{
    FakeStore store;
    store.committed["tag_scan"] = "yes";
    const auto loaded = settings::load_device(store, DeviceSettings{});
    EXPECT_TRUE(loaded.rejected);
    EXPECT_TRUE(loaded.value.tag_scan);  // the defaults
}

TEST(DeviceSettings, SettingsStoredBeforeTheTagScanExistedStillLoad)
{
    FakeStore store;
    store.committed["device_name"] = "Bedroom";
    store.committed["status_led"] = "0";
    const auto loaded = settings::load_device(store, DeviceSettings{});
    EXPECT_FALSE(loaded.rejected);
    EXPECT_EQ(loaded.value.name.view(), "Bedroom");
    EXPECT_FALSE(loaded.value.status_led);
    EXPECT_TRUE(loaded.value.tag_scan);  // not stored: the default
}

TEST(DeviceSettings, StatusLedOtherThanZeroOrOneRejectsTheRecord)
{
    FakeStore store;
    store.committed["device_name"] = "Bedroom";
    store.committed["status_led"] = "off";
    const auto loaded = settings::load_device(store, DeviceSettings{});
    EXPECT_TRUE(loaded.rejected);
    EXPECT_TRUE(loaded.value.status_led);
    EXPECT_TRUE(loaded.value.name.empty());
}

TEST(DeviceSettings, NameMustBeUtf8)
{
    DeviceSettings d;
    for (const char *ok : {"", "Living room", "Küche", "Büro 2", "日本", "🌡 Sensor"}) {
        d.name.set(ok);
        EXPECT_FALSE(settings::validate(d)) << ok;
    }
    const char *bad[] = {
        "\xC3",              // truncated two-byte sequence
        "a\xC3",             // truncated at the end
        "\x80",              // continuation byte alone
        "\xC0\xAF",          // overlong encoding of '/'
        "\xED\xA0\x80",      // surrogate
        "\xF4\x90\x80\x80",  // beyond U+10FFFF
        "\xFF",
    };
    for (const char *b : bad) {
        d.name.set(b);
        EXPECT_EQ(settings::validate(d), DeviceProblem::NameNotUtf8) << "byte 0x" << std::hex
                                                                     << (static_cast<unsigned>(b[0]) & 0xFF);
    }
}

TEST(DeviceSettings, NameMayNotContainControlCharacters)
{
    DeviceSettings d;
    d.name.set("Living\nroom");
    EXPECT_EQ(settings::validate(d), DeviceProblem::NameControlCharacters);
    d.name.set("tab\there");
    EXPECT_EQ(settings::validate(d), DeviceProblem::NameControlCharacters);
}

// --- Configuration over MQTT, Wi-Fi power save, sensors ------------------------------------------

TEST(DeviceSettings, MqttConfigIsOnByDefaultAndRoundTrips)
{
    FakeStore store;
    EXPECT_TRUE(settings::load_device(store, DeviceSettings{}).value.mqtt_config);
    DeviceSettings d;
    d.mqtt_config = false;
    EXPECT_FALSE(settings::save_device(store, d));
    EXPECT_EQ(store.committed[key::kMqttConfig], "0");
    EXPECT_FALSE(settings::load_device(store, DeviceSettings{}).value.mqtt_config);
}

TEST(SettingsStore, PowerSaveRoundTripsAndAnUnknownValueRejectsTheRecord)
{
    FakeStore store;
    net::NetSettings s = defaults();
    s.power_save = net::PowerSave::Max;
    EXPECT_FALSE(settings::save_net(store, s));
    EXPECT_EQ(settings::load_net(store, net::NetSettings{}).value.power_save, net::PowerSave::Max);
    store.committed[key::kWifiPowerSave] = "turbo";
    EXPECT_TRUE(settings::load_net(store, defaults()).rejected);
}

TEST(SensorSettings, DefaultsWhenNothingIsStored)
{
    FakeStore store;
    const auto loaded = settings::load_sensors(store, sensors::SensorSettings{});
    EXPECT_EQ(loaded.stored_fields, 0);
    EXPECT_EQ(loaded.value.scd41, sensors::Scd41Mode::SingleShot);
    EXPECT_EQ(loaded.value.scd41_interval_s, 15);
    EXPECT_TRUE(loaded.value.sht45);
    EXPECT_TRUE(loaded.value.sgp41);
    EXPECT_TRUE(loaded.value.bmp580);
}

TEST(SensorSettings, RoundTrip)
{
    FakeStore store;
    sensors::SensorSettings s;
    s.scd41 = sensors::Scd41Mode::LowPower;
    s.scd41_interval_s = 60;
    s.sht45 = false;
    s.sgp41 = false;
    s.bmp580 = false;
    EXPECT_FALSE(settings::save_sensors(store, s));
    EXPECT_EQ(store.committed[key::kSht45], "0");
    EXPECT_EQ(store.committed[key::kScd41Mode], "low_power");
    EXPECT_EQ(store.committed[key::kScd41Interval], "60");
    const auto loaded = settings::load_sensors(store, sensors::SensorSettings{});
    EXPECT_EQ(loaded.stored_fields, 5);
    EXPECT_FALSE(loaded.value.sht45);
    EXPECT_EQ(loaded.value.scd41, sensors::Scd41Mode::LowPower);
    EXPECT_EQ(loaded.value.scd41_interval_s, 60);
    EXPECT_FALSE(loaded.value.sgp41);
    EXPECT_FALSE(loaded.value.bmp580);
}

TEST(SensorSettings, InvalidValuesAreRejected)
{
    FakeStore store;
    sensors::SensorSettings s;
    s.scd41_interval_s = 5;
    EXPECT_EQ(settings::save_sensors(store, s), SaveError::Invalid);
    EXPECT_EQ(store.writes, 0);
    store.committed[key::kScd41Mode] = "fast";
    EXPECT_TRUE(settings::load_sensors(store, sensors::SensorSettings{}).rejected);
    store.committed[key::kScd41Mode] = "periodic";
    store.committed[key::kScd41Interval] = "4000";
    EXPECT_TRUE(settings::load_sensors(store, sensors::SensorSettings{}).rejected);
}

TEST(SensorSettings, Co2AgeFollowsTheMode)
{
    sensors::SensorSettings s;
    EXPECT_EQ(sensors::co2_max_age_s(s), 90u);  // two 15 s shots and a minute
    s.scd41_interval_s = 300;
    EXPECT_EQ(sensors::co2_max_age_s(s), 11u * 60);
    s.scd41_interval_s = 60;
    EXPECT_EQ(sensors::co2_max_age_s(s), 180u);
    s.scd41 = sensors::Scd41Mode::Periodic;
    EXPECT_EQ(sensors::scd41_period_s(s), 5u);
    s.scd41 = sensors::Scd41Mode::LowPower;
    EXPECT_EQ(sensors::scd41_period_s(s), 30u);
}

TEST(SensorSettings, SelfCalibrationPeriodsFollowTheShotInterval)
{
    using sensors::Scd41AscPeriods;
    sensors::SensorSettings s;
    EXPECT_EQ(sensors::scd41_asc_periods(s), (Scd41AscPeriods{880, 3120}));  // every 15 s: 20 times 44 and 156
    s.scd41_interval_s = 300;
    EXPECT_EQ(sensors::scd41_asc_periods(s), (Scd41AscPeriods{44, 156}));  // what Sensirion's hours assume
    s.scd41_interval_s = 600;
    EXPECT_EQ(sensors::scd41_asc_periods(s), (Scd41AscPeriods{24, 80}));  // halved, 22 and 78, rounded up to multiples of 4
    s.scd41_interval_s = 60;
    EXPECT_EQ(sensors::scd41_asc_periods(s), (Scd41AscPeriods{220, 780}));
    s.scd41_interval_s = sensors::kMinScd41IntervalS;
    EXPECT_EQ(sensors::scd41_asc_periods(s), (Scd41AscPeriods{1320, 4680}));
    s.scd41_interval_s = sensors::kMaxScd41IntervalS;
    EXPECT_EQ(sensors::scd41_asc_periods(s), (Scd41AscPeriods{4, 12}));  // never 0: that would correct at once
    s.scd41_interval_s = 7;  // below the range; still a multiple of 4
    EXPECT_EQ(sensors::scd41_asc_periods(s).initial_h % 4, 0);
}

TEST(SensorSettings, SelfCalibrationPeriodsAreSensirionsInThePeriodicModes)
{
    using sensors::Scd41AscPeriods;
    sensors::SensorSettings s;
    for (const auto mode : {sensors::Scd41Mode::LowPower, sensors::Scd41Mode::Periodic, sensors::Scd41Mode::Off}) {
        s.scd41 = mode;
        EXPECT_EQ(sensors::scd41_asc_periods(s), (Scd41AscPeriods{44, 156}));
    }
}

TEST(DeviceSettings, RadioAlwaysOnConflictsWithTheTagScan)
{
    DeviceSettings d;
    net::NetSettings n;
    n.power_save = net::PowerSave::Off;
    EXPECT_TRUE(settings::radio_conflict(d, n));
    d.tag_scan = false;
    EXPECT_FALSE(settings::radio_conflict(d, n));
}

// --- The display's refresh interval ---------------------------------------------------------------

TEST(DeviceSettings, DisplayRefreshIsAMinuteByDefaultAndRoundTrips)
{
    FakeStore store;
    EXPECT_EQ(settings::load_device(store, DeviceSettings{}).value.display_refresh_s, 60);
    DeviceSettings d;
    d.display_refresh_s = 300;
    EXPECT_FALSE(settings::save_device(store, d));
    EXPECT_EQ(store.committed[key::kDisplayRefresh], "300");
    EXPECT_EQ(settings::load_device(store, DeviceSettings{}).value.display_refresh_s, 300);
}

TEST(DeviceSettings, DisplayRefreshOutOfRangeIsNotSavedAndRejectsAStoredRecord)
{
    FakeStore store;
    DeviceSettings d;
    for (const uint16_t seconds : {uint16_t{0}, uint16_t{9}, uint16_t{3601}}) {
        d.display_refresh_s = seconds;
        EXPECT_EQ(settings::validate(d), DeviceProblem::DisplayRefresh) << seconds;
        EXPECT_EQ(settings::save_device(store, d), SaveError::Invalid) << seconds;
    }
    EXPECT_TRUE(store.committed.empty());
    for (const uint16_t seconds : {uint16_t{10}, uint16_t{3600}}) {
        d.display_refresh_s = seconds;
        EXPECT_FALSE(settings::validate(d)) << seconds;
    }

    store.committed["device_name"] = "Bedroom";
    for (const char *stored : {"5", "sometimes", "060"}) {
        store.committed[key::kDisplayRefresh] = stored;
        const auto loaded = settings::load_device(store, DeviceSettings{});
        EXPECT_TRUE(loaded.rejected) << stored;
        EXPECT_EQ(loaded.value.display_refresh_s, 60) << stored;
        EXPECT_TRUE(loaded.value.name.empty()) << stored;
    }
}

TEST(DeviceSettings, SettingsStoredBeforeTheDisplayExistedStillLoad)
{
    FakeStore store;
    store.committed["device_name"] = "Bedroom";
    store.committed["tag_scan"] = "0";
    const auto loaded = settings::load_device(store, DeviceSettings{});
    EXPECT_FALSE(loaded.rejected);
    EXPECT_EQ(loaded.value.name.view(), "Bedroom");
    EXPECT_EQ(loaded.value.display_refresh_s, 60);  // not stored: the default
}

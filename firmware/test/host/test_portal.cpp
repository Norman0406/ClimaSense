#include <array>
#include <cstdint>
#include <string>
#include <string_view>
#include <vector>

#include <gmock/gmock.h>
#include <gtest/gtest.h>

#include "board/sensor_latch.h"
#include "net/networks.h"
#include "portal/dns_answer.h"
#include "portal/form.h"
#include "portal/page.h"

using ::testing::ElementsAreArray;
using ::testing::HasSubstr;
using ::testing::Not;

namespace {

constexpr std::array<uint8_t, 4> kIp{192, 168, 4, 1};

// A DNS query for `name` with `type`, as a phone would send it.
std::vector<uint8_t> make_query(std::string_view name, uint16_t type, uint16_t flags = 0x0100, uint16_t qdcount = 1)
{
    std::vector<uint8_t> q{0x12, 0x34, static_cast<uint8_t>(flags >> 8), static_cast<uint8_t>(flags),
                           static_cast<uint8_t>(qdcount >> 8), static_cast<uint8_t>(qdcount), 0, 0, 0, 0, 0, 0};
    std::size_t start = 0;
    while (start <= name.size()) {
        const std::size_t dot = std::min(name.find('.', start), name.size());
        q.push_back(static_cast<uint8_t>(dot - start));
        q.insert(q.end(), name.begin() + static_cast<std::ptrdiff_t>(start), name.begin() + static_cast<std::ptrdiff_t>(dot));
        start = dot + 1;
    }
    q.push_back(0);
    q.insert(q.end(), {static_cast<uint8_t>(type >> 8), static_cast<uint8_t>(type), 0x00, 0x01});
    return q;
}

std::optional<std::vector<uint8_t>> answer(const std::vector<uint8_t> &query, std::size_t room = 512)
{
    std::vector<uint8_t> out(room);
    const auto n = portal::build_dns_answer(query, kIp, out);
    if (!n) {
        return std::nullopt;
    }
    out.resize(*n);
    return out;
}

net::NetSettings current_net()
{
    net::NetSettings s;
    s.ssid.set("home");
    s.password.set("old-password");
    s.country.set("CH");
    s.sntp_server.set("ch.pool.ntp.org");
    s.timezone.set("CET-1CEST,M3.5.0,M10.5.0/3");
    return s;
}

bool has_error(const portal::FormResult &r, std::string_view field)
{
    return std::any_of(r.errors.begin(), r.errors.end(), [&](const portal::FieldError &e) { return e.field == field; });
}

}  // namespace

// --- DNS ---------------------------------------------------------------------------------------

TEST(DnsAnswer, AQuestionGetsTheDevicesAddress)
{
    const auto q = make_query("connectivitycheck.gstatic.com", 1);
    const auto a = answer(q);
    ASSERT_TRUE(a);
    ASSERT_EQ(a->size(), q.size() + 16);
    EXPECT_EQ((*a)[0], 0x12);  // same ID
    EXPECT_EQ((*a)[1], 0x34);
    EXPECT_EQ((*a)[2], 0x85);  // response, authoritative, recursion desired copied
    EXPECT_EQ((*a)[3], 0x00);  // no error
    EXPECT_EQ((*a)[5], 1);     // one question
    EXPECT_EQ((*a)[7], 1);     // one answer
    const std::vector<uint8_t> record(a->end() - 16, a->end());
    EXPECT_THAT(record, ElementsAreArray({0xC0, 0x0C, 0x00, 0x01, 0x00, 0x01, 0x00, 0x00, 0x00, 0x3C, 0x00, 0x04,
                                          192, 168, 4, 1}));
    EXPECT_TRUE(std::equal(q.begin() + 12, q.end(), a->begin() + 12));  // question copied
}

TEST(DnsAnswer, AaaaQuestionGetsAnEmptyAnswer)
{
    const auto q = make_query("captive.apple.com", 28);
    const auto a = answer(q);
    ASSERT_TRUE(a);
    EXPECT_EQ(a->size(), q.size());
    EXPECT_EQ((*a)[7], 0);     // no answer: the client falls back to IPv4
    EXPECT_EQ((*a)[3] & 0x0F, 0);
}

TEST(DnsAnswer, AdditionalRecordsAreDropped)
{
    auto q = make_query("example.com", 1);
    q[11] = 1;  // ARCOUNT 1: an EDNS OPT record follows
    q.insert(q.end(), {0x00, 0x00, 0x29, 0x10, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00});
    const auto a = answer(q);
    ASSERT_TRUE(a);
    EXPECT_EQ((*a)[11], 0);
    EXPECT_EQ(a->size(), q.size() - 11 + 16);
}

TEST(DnsAnswer, IgnoresWhatIsNotAPlainQuery)
{
    EXPECT_FALSE(answer(make_query("example.com", 1, 0x8100)));     // a response
    EXPECT_FALSE(answer(make_query("example.com", 1, 0x0900)));     // opcode 1
    EXPECT_FALSE(answer(make_query("example.com", 1, 0x0100, 2)));  // two questions
    EXPECT_FALSE(answer(make_query("example.com", 1, 0x0100, 0)));  // none
}

TEST(DnsAnswer, RejectsMalformedPackets)
{
    const auto q = make_query("example.com", 1);
    EXPECT_FALSE(answer(std::vector<uint8_t>(q.begin(), q.begin() + 11)));  // short header
    EXPECT_FALSE(answer(std::vector<uint8_t>(q.begin(), q.begin() + 16)));  // cut inside the name
    EXPECT_FALSE(answer(std::vector<uint8_t>(q.begin(), q.end() - 2)));     // cut in type/class

    auto pointer = q;
    pointer[12] = 0xC0;  // compression pointer in the question
    EXPECT_FALSE(answer(pointer));

    auto overlong = q;
    overlong[12] = 63;   // label longer than the packet
    EXPECT_FALSE(answer(overlong));
}

TEST(DnsAnswer, NeedsRoomForTheAnswer)
{
    const auto q = make_query("example.com", 1);
    EXPECT_FALSE(answer(q, q.size() + 15));
    EXPECT_TRUE(answer(q, q.size() + 16));
}

// --- URL decoding and form values ----------------------------------------------------------------

TEST(UrlDecode, DecodesPlusAndPercent)
{
    EXPECT_EQ(portal::url_decode("a+b%20c"), "a b c");
    EXPECT_EQ(portal::url_decode("K%C3%BCche"), "Küche");
    EXPECT_EQ(portal::url_decode("100%25"), "100%");
    EXPECT_EQ(portal::url_decode(""), "");
}

TEST(UrlDecode, RejectsBrokenEscapes)
{
    EXPECT_FALSE(portal::url_decode("%"));
    EXPECT_FALSE(portal::url_decode("abc%2"));
    EXPECT_FALSE(portal::url_decode("%G1"));
    EXPECT_FALSE(portal::url_decode("%1g"));
}

TEST(FormValue, FindsDecodedValues)
{
    const std::string_view body = "ssid=Home+Net&password=p%26w&name=&open&na%6De2=x";
    EXPECT_EQ(portal::form_value(body, "ssid").value, "Home Net");
    EXPECT_EQ(portal::form_value(body, "password").value, "p&w");
    const auto name = portal::form_value(body, "name");
    EXPECT_EQ(name.status, portal::FieldStatus::Present);
    EXPECT_EQ(name.value, "");
    EXPECT_EQ(portal::form_value(body, "open").status, portal::FieldStatus::Present);  // no '='
    EXPECT_EQ(portal::form_value(body, "name2").value, "x");                            // encoded key
    EXPECT_EQ(portal::form_value(body, "tz").status, portal::FieldStatus::Missing);
}

TEST(FormValue, FirstOccurrenceWinsAndMalformedIsReported)
{
    EXPECT_EQ(portal::form_value("a=1&a=2", "a").value, "1");
    EXPECT_EQ(portal::form_value("a=%zz", "a").status, portal::FieldStatus::Malformed);
}

// --- Applying the form ---------------------------------------------------------------------------

TEST(ApplyForm, EmptyPasswordKeepsTheStoredOneForTheSameNetwork)
{
    const auto r = portal::apply_form("ssid=home&password=&name=Kitchen", current_net(), {});
    ASSERT_TRUE(r.ok());
    EXPECT_EQ(r.net.password.view(), "old-password");
    EXPECT_EQ(r.device.name.view(), "Kitchen");
}

TEST(ApplyForm, NewNetworkNeedsItsPassword)
{
    const auto r = portal::apply_form("ssid=office&password=", current_net(), {});
    EXPECT_TRUE(has_error(r, portal::field::kPassword));

    const auto ok = portal::apply_form("ssid=office&password=new-password", current_net(), {});
    ASSERT_TRUE(ok.ok());
    EXPECT_EQ(ok.net.ssid.view(), "office");
    EXPECT_EQ(ok.net.password.view(), "new-password");
}

TEST(ApplyForm, OpenNetworkClearsThePassword)
{
    const auto r = portal::apply_form("ssid=cafe&password=&open=1", current_net(), {});
    ASSERT_TRUE(r.ok());
    EXPECT_TRUE(r.net.password.empty());

    const auto both = portal::apply_form("ssid=cafe&password=something&open=1", current_net(), {});
    EXPECT_TRUE(has_error(both, portal::field::kPassword));
}

TEST(ApplyForm, PasswordRulesComeFromTheSettings)
{
    const auto r = portal::apply_form("ssid=home&password=short", current_net(), {});
    ASSERT_TRUE(has_error(r, portal::field::kPassword));
    EXPECT_THAT(r.errors[0].message, HasSubstr("8 to 63"));
}

TEST(ApplyForm, CountryIsUpperCasedAndChecked)
{
    const auto r = portal::apply_form("country=de", current_net(), {});
    ASSERT_TRUE(r.ok());
    EXPECT_EQ(r.net.country.view(), "DE");
    EXPECT_TRUE(has_error(portal::apply_form("country=CHE", current_net(), {}), portal::field::kCountry));
    EXPECT_TRUE(has_error(portal::apply_form("country=C", current_net(), {}), portal::field::kCountry));
    EXPECT_TRUE(has_error(portal::apply_form("country=C1", current_net(), {}), portal::field::kCountry));
}

TEST(ApplyForm, TooLongAndMalformedFieldsAreErrors)
{
    const std::string long_ssid = "ssid=" + std::string(33, 'x') + "&password=new-password";
    EXPECT_TRUE(has_error(portal::apply_form(long_ssid, current_net(), {}), portal::field::kSsid));
    EXPECT_TRUE(has_error(portal::apply_form("name=%zz", current_net(), {}), portal::field::kName));
    EXPECT_TRUE(has_error(portal::apply_form("name=%C3", current_net(), {}), portal::field::kName));  // not UTF-8
}

TEST(ApplyForm, MissingFieldsKeepTheirValues)
{
    settings::DeviceSettings device;
    device.name.set("Office");
    const auto r = portal::apply_form("", current_net(), device);
    ASSERT_TRUE(r.ok());
    EXPECT_EQ(r.net.ssid.view(), "home");
    EXPECT_EQ(r.net.password.view(), "old-password");
    EXPECT_EQ(r.device.name.view(), "Office");
}

TEST(ApplyForm, StatusLedCheckbox)
{
    settings::DeviceSettings on;
    // The section marker without the checkbox: unticked, so off.
    auto r = portal::apply_form("device_form=1&name=Bedroom", current_net(), on);
    ASSERT_TRUE(r.ok());
    EXPECT_FALSE(r.device.status_led);
    r = portal::apply_form("device_form=1&led=1", current_net(), r.device);
    ASSERT_TRUE(r.ok());
    EXPECT_TRUE(r.device.status_led);
    // Without the marker (a form from elsewhere): kept.
    settings::DeviceSettings off;
    off.status_led = false;
    r = portal::apply_form("name=Bedroom", current_net(), off);
    ASSERT_TRUE(r.ok());
    EXPECT_FALSE(r.device.status_led);
}

TEST(ApplyForm, TagScanCheckbox)
{
    settings::DeviceSettings off;
    auto r = portal::apply_form("device_form=1&led=1&tags=1", current_net(), off);
    ASSERT_TRUE(r.ok());
    EXPECT_TRUE(r.device.tag_scan);
    EXPECT_TRUE(r.device.status_led);
    // The section marker without the checkbox: unticked, so off.
    r = portal::apply_form("device_form=1&led=1", current_net(), r.device);
    ASSERT_TRUE(r.ok());
    EXPECT_FALSE(r.device.tag_scan);
    // Without the marker (a form from elsewhere): kept.
    settings::DeviceSettings on;
    on.tag_scan = true;
    r = portal::apply_form("name=Hall", current_net(), on);
    ASSERT_TRUE(r.ok());
    EXPECT_TRUE(r.device.tag_scan);
}

TEST(ApplyForm, FirstSetupOfAnUnconfiguredDevice)
{
    net::NetSettings blank = current_net();
    blank.ssid.set("");
    blank.password.set("");
    const auto r = portal::apply_form("ssid=home&password=first-password&name=Bedroom", blank, {});
    ASSERT_TRUE(r.ok());
    EXPECT_EQ(r.net.ssid.view(), "home");
    EXPECT_EQ(r.device.name.view(), "Bedroom");
}

TEST(ApplyForm, NetworkChosenFromTheList)
{
    const auto r = portal::apply_form("network=n%3Aoffice&ssid=ignored&password=new-password", current_net(), {});
    ASSERT_TRUE(r.ok());
    EXPECT_EQ(r.net.ssid.view(), "office");
    EXPECT_EQ(r.net.password.view(), "new-password");

    // The same rules as typing: a new network needs its password...
    EXPECT_TRUE(has_error(portal::apply_form("network=n%3Aoffice&password=", current_net(), {}),
                          portal::field::kPassword));
    // ...the stored network keeps its password.
    const auto same = portal::apply_form("network=n%3Ahome&password=", current_net(), {});
    ASSERT_TRUE(same.ok());
    EXPECT_EQ(same.net.password.view(), "old-password");
}

TEST(ApplyForm, NetworkNamesKeepSpacesAndOddCharacters)
{
    const auto r = portal::apply_form("network=n%3A+My+Net+%26+Co%3A+&open=1", current_net(), {});
    ASSERT_TRUE(r.ok());
    EXPECT_EQ(r.net.ssid.view(), " My Net & Co: ");
}

TEST(ApplyForm, OtherNetworkTakesTheTypedName)
{
    const auto r = portal::apply_form("network=other&ssid=hidden-net&password=hidden-password", current_net(), {});
    ASSERT_TRUE(r.ok());
    EXPECT_EQ(r.net.ssid.view(), "hidden-net");
    EXPECT_EQ(r.net.password.view(), "hidden-password");

    // The stored network typed in again (it was out of range): its password stays.
    const auto same = portal::apply_form("network=other&ssid=home&password=", current_net(), {});
    ASSERT_TRUE(same.ok());
    EXPECT_EQ(same.net.password.view(), "old-password");
}

TEST(ApplyForm, OtherNetworkNeedsAName)
{
    const auto r = portal::apply_form("network=other&ssid=&password=whatever1", current_net(), {});
    ASSERT_TRUE(has_error(r, portal::field::kSsid));
    EXPECT_EQ(r.net.ssid.view(), "home");  // unchanged
    EXPECT_TRUE(has_error(portal::apply_form("network=other&password=whatever1", current_net(), {}),
                          portal::field::kSsid));
    const std::string long_name = "network=other&ssid=" + std::string(33, 'x') + "&password=whatever1";
    EXPECT_TRUE(has_error(portal::apply_form(long_name, current_net(), {}), portal::field::kSsid));
}

TEST(ApplyForm, ANetworkCalledOtherIsNotTheOtherChoice)
{
    const auto r = portal::apply_form("network=n%3Aother&ssid=&open=1", current_net(), {});
    ASSERT_TRUE(r.ok());
    EXPECT_EQ(r.net.ssid.view(), "other");
}

TEST(ApplyForm, NoChoiceKeepsTheCurrentNetwork)
{
    const auto r = portal::apply_form("network=&ssid=typed&password=", current_net(), {});
    ASSERT_TRUE(r.ok());
    EXPECT_EQ(r.net.ssid.view(), "home");
    EXPECT_EQ(r.net.password.view(), "old-password");
}

TEST(ApplyForm, BrokenChoiceIsAnError)
{
    EXPECT_TRUE(has_error(portal::apply_form("network=office", current_net(), {}), portal::field::kSsid));
    EXPECT_TRUE(has_error(portal::apply_form("network=n%3A", current_net(), {}), portal::field::kSsid));
    EXPECT_TRUE(has_error(portal::apply_form("network=%zz", current_net(), {}), portal::field::kSsid));
    const std::string long_choice = "network=n%3A" + std::string(33, 'x') + "&open=1";
    EXPECT_TRUE(has_error(portal::apply_form(long_choice, current_net(), {}), portal::field::kSsid));
}

// --- Pages ---------------------------------------------------------------------------------------

TEST(Page, EscapesHtml)
{
    EXPECT_EQ(portal::html_escape("<a href=\"x\">'&'</a>"), "&lt;a href=&quot;x&quot;&gt;&#39;&amp;&#39;&lt;/a&gt;");
}

TEST(Page, NetworkNamesFromTheScanAreEscaped)
{
    const net::NetSettings net = current_net();
    const settings::DeviceSettings device;
    const std::vector<net::AccessPoint> networks{{"<script>alert(1)</script>", -50, true}};
    portal::PageModel m;
    m.device_id = "climasense-a1b2c3";
    m.net = &net;
    m.device = &device;
    m.networks = networks;
    const std::string page = portal::render_settings_page(m);
    // The hostile name never appears as markup, only escaped.
    EXPECT_THAT(page, Not(HasSubstr("<script>alert(1)")));
    EXPECT_THAT(page, Not(HasSubstr("alert(1)</script>")));
    EXPECT_THAT(page, HasSubstr("&lt;script&gt;alert(1)&lt;/script&gt;"));
    // The page has exactly one script of its own and no other.
    std::size_t scripts = 0;
    for (std::size_t at = page.find("<script"); at != std::string::npos; at = page.find("<script", at + 1)) {
        ++scripts;
    }
    EXPECT_EQ(scripts, 1u);
}

TEST(Page, StatusLedCheckboxShowsTheSetting)
{
    const net::NetSettings net = current_net();
    settings::DeviceSettings device;
    portal::PageModel m;
    m.net = &net;
    m.device = &device;
    EXPECT_THAT(portal::render_settings_page(m), HasSubstr("name=\"led\" value=\"1\" checked"));
    EXPECT_THAT(portal::render_settings_page(m), HasSubstr("name=\"device_form\""));
    device.status_led = false;
    EXPECT_THAT(portal::render_settings_page(m), Not(HasSubstr("name=\"led\" value=\"1\" checked")));
}

TEST(Page, TagScanCheckboxShowsTheSetting)
{
    const net::NetSettings net = current_net();
    settings::DeviceSettings device;
    portal::PageModel m;
    m.net = &net;
    m.device = &device;
    EXPECT_THAT(portal::render_settings_page(m), HasSubstr("name=\"tags\" value=\"1\" checked>"));  // the default
    EXPECT_THAT(portal::render_settings_page(m), HasSubstr("<span>Listen for Find Hub tags</span>"));  // no hint
    device.tag_scan = false;
    EXPECT_THAT(portal::render_settings_page(m), HasSubstr("name=\"tags\" value=\"1\">"));
    // Without settings to show (should not happen): on, the default.
    m.device = nullptr;
    EXPECT_THAT(portal::render_settings_page(m), HasSubstr("name=\"tags\" value=\"1\" checked>"));
}

TEST(Page, NeverContainsThePassword)
{
    const net::NetSettings net = current_net();
    const settings::DeviceSettings device;
    portal::PageModel m;
    m.net = &net;
    m.device = &device;
    m.password_stored = true;
    const std::string page = portal::render_settings_page(m);
    EXPECT_THAT(page, Not(HasSubstr("old-password")));
    EXPECT_THAT(page, HasSubstr("leave empty to keep the stored one"));
    EXPECT_THAT(page, HasSubstr("id=\"open\" name=\"open\" value=\"1\">"));  // a password is stored
}

TEST(Page, OpenNetworkToggleShowsAStoredOpenNetwork)
{
    net::NetSettings net = current_net();
    net.password.set("");
    const settings::DeviceSettings device;
    portal::PageModel m;
    m.net = &net;
    m.device = &device;
    EXPECT_THAT(portal::render_settings_page(m), HasSubstr("id=\"open\" name=\"open\" value=\"1\" checked>"));

    const net::NetSettings none;  // nothing set up yet: no choice made
    m.net = &none;
    EXPECT_THAT(portal::render_settings_page(m), HasSubstr("id=\"open\" name=\"open\" value=\"1\">"));
}

TEST(Page, ShowsErrorsAndTheUsersInput)
{
    const auto result = portal::apply_form("ssid=office&password=&name=%22Lab%22", current_net(), {});
    ASSERT_FALSE(result.ok());
    portal::PageModel m;
    m.net = &result.net;
    m.device = &result.device;
    m.errors = result.errors;
    const std::string page = portal::render_settings_page(m);
    EXPECT_THAT(page, HasSubstr("Not saved"));
    EXPECT_THAT(page, HasSubstr("enter the password of the new network"));
    EXPECT_THAT(page, HasSubstr("value=\"office\""));         // the input is kept
    EXPECT_THAT(page, HasSubstr("value=\"&quot;Lab&quot;\"")); // and escaped
}

TEST(Page, SavedPageNamesDeviceAndNetwork)
{
    const std::string page = portal::render_saved_page("Küche <1>", "home");
    EXPECT_THAT(page, HasSubstr("Küche &lt;1&gt;"));
    EXPECT_THAT(page, HasSubstr("joins <b>home</b>"));
}

TEST(Page, SelectorListsNetworkNamesStrongestFirst)
{
    const auto networks = net::tidy_networks({{"weak-one", -85, true}, {"cafe", -65, false}, {"home", -50, true}});
    const std::string options = portal::render_network_options(networks, "home");
    const auto home = options.find("value=\"n:home\"");
    const auto cafe = options.find("value=\"n:cafe\"");
    const auto weak = options.find("value=\"n:weak-one\"");
    const auto other = options.find("value=\"other\"");
    ASSERT_NE(home, std::string::npos);
    ASSERT_NE(cafe, std::string::npos);
    ASSERT_NE(weak, std::string::npos);
    ASSERT_NE(other, std::string::npos);
    EXPECT_LT(home, cafe);
    EXPECT_LT(cafe, weak);
    EXPECT_LT(weak, other);  // "other" comes last
    // The name alone; whether a network is open stays in data-open for the page's script.
    EXPECT_THAT(options, HasSubstr("value=\"n:home\" data-open=\"0\" data-saved selected>home</option>"));
    EXPECT_THAT(options, HasSubstr("value=\"n:cafe\" data-open=\"1\">cafe</option>"));
    EXPECT_THAT(options, HasSubstr(">weak-one</option>"));
    EXPECT_THAT(options, HasSubstr("<option value=\"other\">"));  // not selected
    EXPECT_THAT(options, Not(HasSubstr("Choose a network")));     // a network is set
}

TEST(Page, SavedNetworkNotNearbyIsShownAsOther)
{
    const std::vector<net::AccessPoint> networks{{"cafe", -65, false}};
    const std::string options = portal::render_network_options(networks, "home");
    EXPECT_THAT(options, HasSubstr("<option value=\"other\" data-saved selected>"));
    EXPECT_THAT(options, Not(HasSubstr("selected>cafe")));

    const net::NetSettings net = current_net();
    portal::PageModel m;
    m.net = &net;
    m.networks = networks;
    const std::string page = portal::render_settings_page(m);
    EXPECT_THAT(page, HasSubstr("name=\"ssid\" id=\"ssid\" value=\"home\""));  // the name to edit
    EXPECT_THAT(page, HasSubstr("Not found nearby"));
}

TEST(Page, UnconfiguredDeviceAsksForAChoice)
{
    const std::vector<net::AccessPoint> networks{{"cafe", -65, false}};
    const std::string options = portal::render_network_options(networks, "");
    EXPECT_THAT(options, HasSubstr("<option value=\"\" selected>Choose a network"));
    EXPECT_THAT(options, HasSubstr("<option value=\"other\">"));

    const std::string none = portal::render_network_options({}, "");
    EXPECT_THAT(none, HasSubstr("No networks found nearby"));
    EXPECT_THAT(none, HasSubstr("<option value=\"other\">"));  // a hidden network can still be entered
}

TEST(Page, SelectorEscapesNetworkNamesInValueAndText)
{
    const std::vector<net::AccessPoint> networks{{"a\"b<c>&'", -50, true}};
    const std::string options = portal::render_network_options(networks, "");
    EXPECT_THAT(options, HasSubstr("value=\"n:a&quot;b&lt;c&gt;&amp;&#39;\""));
    EXPECT_THAT(options, HasSubstr(">a&quot;b&lt;c&gt;&amp;&#39;</option>"));
    EXPECT_THAT(options, Not(HasSubstr("<c>")));
}

TEST(Page, SettingsPageHasTheSelectorAndRescan)
{
    const net::NetSettings net = current_net();
    const std::vector<net::AccessPoint> networks{{"home", -50, true}};
    portal::PageModel m;
    m.net = &net;
    m.networks = networks;
    const std::string page = portal::render_settings_page(m);
    EXPECT_THAT(page, HasSubstr("<select name=\"network\" id=\"network\">"));
    EXPECT_THAT(page, HasSubstr("href=\"/scan\""));       // works without the script too
    EXPECT_THAT(page, HasSubstr("fetch('/networks')"));
    EXPECT_THAT(page, HasSubstr("name=\"ssid\""));         // the field for a hidden network
    EXPECT_THAT(page, Not(HasSubstr("Not found nearby")));  // the saved network is listed
    for (const char *section : {"Wi-Fi network", "Device", "MQTT broker", "Bluetooth tag scan", "Firmware update"}) {
        EXPECT_THAT(page, HasSubstr(std::string("<h2>") + section + "</h2>"));
    }
}

TEST(Page, RefusedOtherNetworkIsShownAgain)
{
    const std::vector<net::AccessPoint> networks{{"home", -50, true}};
    for (const std::string &body : {std::string("network=other&ssid="), "network=other&ssid=" + std::string(33, 'y')}) {
        const auto result = portal::apply_form(body, current_net(), {});
        ASSERT_FALSE(result.ok());
        EXPECT_TRUE(result.other_network);
        EXPECT_EQ(result.net.ssid.view(), "home");  // the stored network is unchanged...
        portal::PageModel m;
        m.net = &result.net;
        m.networks = networks;
        m.errors = result.errors;
        m.other_network = result.other_network;
        m.other_ssid = result.other_ssid;
        const std::string page = portal::render_settings_page(m);
        // ...but the page shows the choice the user made, with what was typed.
        EXPECT_THAT(page, HasSubstr("<option value=\"other\" selected>"));
        EXPECT_THAT(page, Not(HasSubstr("selected>home")));
        EXPECT_THAT(page, HasSubstr("id=\"ssid\" value=\"" + result.other_ssid + "\" aria-invalid=\"true\""));
    }
}

TEST(Page, FieldsWithErrorsAreMarked)
{
    const auto result = portal::apply_form("network=other&ssid=&mqtt_port=0", current_net(), {});
    ASSERT_FALSE(result.ok());
    portal::PageModel m;
    m.net = &result.net;
    m.device = &result.device;
    m.mqtt = &result.mqtt;
    m.errors = result.errors;
    const std::string page = portal::render_settings_page(m);
    EXPECT_THAT(page, HasSubstr("enter the name of the network"));
    EXPECT_THAT(page, HasSubstr("id=\"mqtt_port\" value=\"1883\" aria-invalid=\"true\""));
}

// --- Network list --------------------------------------------------------------------------------

TEST(Networks, TidyDropsHiddenKeepsStrongestAndSorts)
{
    const auto list = net::tidy_networks({
        {"", -40, true},        // hidden
        {"home", -80, true},
        {"cafe", -70, false},
        {"home", -55, true},    // the stronger "home"
    });
    ASSERT_EQ(list.size(), 2u);
    EXPECT_EQ(list[0].ssid, "home");
    EXPECT_EQ(list[0].rssi, -55);
    EXPECT_EQ(list[1].ssid, "cafe");
    EXPECT_FALSE(list[1].secure);
}

TEST(Networks, TidyKeepsAtMostTwenty)
{
    std::vector<net::AccessPoint> many;
    for (int i = 0; i < 30; ++i) {
        many.push_back({"net" + std::to_string(i), static_cast<int8_t>(-30 - i), true});
    }
    const auto list = net::tidy_networks(many);
    ASSERT_EQ(list.size(), net::kMaxListedNetworks);
    EXPECT_EQ(list.front().ssid, "net0");
}

TEST(Networks, TidyKeepsTheStrongestAccessPointsSecurityAndScanOrderOnTies)
{
    const auto list = net::tidy_networks({
        {"b", -60, true},
        {"mixed", -75, true},
        {"a", -60, true},
        {"mixed", -62, false},  // the stronger access point of "mixed" is open
    });
    ASSERT_EQ(list.size(), 3u);
    EXPECT_EQ(list[0].ssid, "b");  // equal signal: the order of the scan
    EXPECT_EQ(list[1].ssid, "a");
    EXPECT_EQ(list[2].ssid, "mixed");
    EXPECT_EQ(list[2].rssi, -62);
    EXPECT_FALSE(list[2].secure);
}

TEST(SettingsPage, PowerSetupKeepsSettingsButOmitsBothFirmwareRoutes)
{
    portal::PageModel model;
    model.setup_only = true;
    model.radar = true;
    const auto page = portal::render_settings_page(model);
    EXPECT_THAT(page, HasSubstr("name=\"radar_installed\""));
    EXPECT_THAT(page, HasSubstr("id=\"save\""));
    EXPECT_THAT(page, Not(HasSubstr("id=\"fwfile\"")));
    EXPECT_THAT(page, Not(HasSubstr("id=\"fwurl\"")));
    EXPECT_THAT(page, Not(HasSubstr("/update")));
}

// --- Firmware update from a URL ------------------------------------------------------------------

TEST(UrlUpdate, ReadsTheAddressAndTheForceTick)
{
    auto r = portal::parse_url_update(
        "url=https%3A%2F%2Fgithub.com%2FNorman0406%2FClimaSense%2Freleases%2Fdownload%2Fv0.5.0%2Fclimasense-0.5.0.bin");
    ASSERT_TRUE(r.ok()) << r.error;
    EXPECT_EQ(r.url, "https://github.com/Norman0406/ClimaSense/releases/download/v0.5.0/climasense-0.5.0.bin");
    EXPECT_FALSE(r.force);

    r = portal::parse_url_update("url=+http%3A%2F%2F192.168.1.5%3A8000%2Fclimasense.bin+&force=1");
    ASSERT_TRUE(r.ok()) << r.error;
    EXPECT_EQ(r.url, "http://192.168.1.5:8000/climasense.bin");  // spaces around it are dropped
    EXPECT_TRUE(r.force);
}

TEST(UrlUpdate, RefusesWhatIsNotAnHttpAddress)
{
    EXPECT_FALSE(portal::parse_url_update("").ok());
    EXPECT_FALSE(portal::parse_url_update("url=").ok());
    EXPECT_FALSE(portal::parse_url_update("url=ftp%3A%2F%2Fhost%2Fa.bin").ok());
    EXPECT_FALSE(portal::parse_url_update("url=github.com%2Fa.bin").ok());
    EXPECT_FALSE(portal::parse_url_update("url=https%3A%2F%2Fhost%2Fa+b.bin").ok());   // a space inside
    EXPECT_FALSE(portal::parse_url_update("url=https%3A%2F%2Fhost%2Fa.bin+force").ok());  // not the MQTT syntax
    EXPECT_FALSE(portal::parse_url_update("url=%ZZ").ok());                           // malformed escape
    EXPECT_FALSE(portal::parse_url_update("url=https%3A%2F%2F" + std::string(600, 'a')).ok());
}

TEST(Page, FirmwareSectionOffersUrlAndFile)
{
    const net::NetSettings net = current_net();
    const settings::DeviceSettings device;
    portal::PageModel m;
    m.net = &net;
    m.device = &device;
    std::string page = portal::render_settings_page(m);
    EXPECT_THAT(page, HasSubstr("id=\"fwurl\""));
    EXPECT_THAT(page, HasSubstr("id=\"fwfile\""));
    EXPECT_THAT(page, HasSubstr("needs the device on Wi-Fi"));  // not connected
    m.wifi_connected = true;
    EXPECT_THAT(portal::render_settings_page(m), HasSubstr("the device downloads it"));
}

// --- Configuration over MQTT, power save, sensors -----------------------------------------------

TEST(ApplyForm, MqttConfigCheckboxLikeTheLed)
{
    settings::DeviceSettings on;
    auto r = portal::apply_form("device_form=1&led=1", current_net(), on);
    ASSERT_TRUE(r.ok());
    EXPECT_FALSE(r.device.mqtt_config);
    r = portal::apply_form("device_form=1&mqtt_cfg=1", current_net(), on);
    EXPECT_TRUE(r.device.mqtt_config);
    r = portal::apply_form("name=x", current_net(), on);  // no marker: kept
    EXPECT_TRUE(r.device.mqtt_config);
}

TEST(ApplyForm, SensorSections)
{
    sensors::SensorSettings current;
    auto r = portal::apply_form("sensor_form=1&scd41=periodic&scd41_interval=60&bmp58x=1", current_net(), {}, {},
                                current);
    ASSERT_TRUE(r.ok());
    EXPECT_EQ(r.sensors.scd41, sensors::Scd41Mode::Periodic);
    EXPECT_EQ(r.sensors.scd41_interval_s, 60);
    EXPECT_FALSE(r.sensors.sht45);  // unticked
    EXPECT_FALSE(r.sensors.sgp41);
    EXPECT_TRUE(r.sensors.bmp58x);
    r = portal::apply_form("name=x", current_net(), {}, {}, current);  // no marker: kept
    EXPECT_TRUE(r.sensors.sgp41);
    EXPECT_TRUE(has_error(portal::apply_form("scd41=fast", current_net(), {}), portal::field::kScd41Mode));
    EXPECT_TRUE(has_error(portal::apply_form("scd41_interval=5", current_net(), {}), portal::field::kScd41Interval));
    EXPECT_TRUE(has_error(portal::apply_form("scd41_interval=x", current_net(), {}), portal::field::kScd41Interval));
}

TEST(ApplyForm, PowerSave)
{
    settings::DeviceSettings no_scan;
    no_scan.tag_scan = false;
    auto r = portal::apply_form("wifi_ps=off", current_net(), no_scan);
    ASSERT_TRUE(r.ok());
    EXPECT_EQ(r.net.power_save, net::PowerSave::Off);
    EXPECT_TRUE(has_error(portal::apply_form("wifi_ps=fast", current_net(), {}), portal::field::kPowerSave));
    // Off with the Bluetooth scan on (the default) cannot run.
    EXPECT_TRUE(has_error(portal::apply_form("wifi_ps=off", current_net(), {}), portal::field::kPowerSave));
}

TEST(SettingsPage, OneSectionPerSensor)
{
    portal::PageModel m;
    m.device_id = "climasense-abc123";
    sensors::SensorSettings s;
    s.scd41 = sensors::Scd41Mode::LowPower;
    s.sgp41 = false;
    m.sensors = &s;
    const std::string page = portal::render_settings_page(m);
    EXPECT_THAT(page, HasSubstr("<h2>Temperature and humidity (SHT45)</h2>"));
    EXPECT_THAT(page, HasSubstr("<h2>CO2 (SCD41)</h2>"));
    EXPECT_THAT(page, HasSubstr("<h2>VOC and NOx (SGP41)</h2>"));
    EXPECT_THAT(page, HasSubstr("<h2>Pressure (BMP58x)</h2>"));  // no board given
    m.pressure_sensor = "BMP581";
    EXPECT_THAT(portal::render_settings_page(m), HasSubstr("<h2>Pressure (BMP581)</h2>"));
    EXPECT_THAT(page, HasSubstr("<option value=\"low_power\" selected>"));
    EXPECT_THAT(page, HasSubstr("name=\"scd41_interval\" id=\"scd41_interval\" value=\"15\""));
    EXPECT_THAT(page, HasSubstr("name=\"sgp41\" value=\"1\"><span>"));  // not checked
    EXPECT_THAT(page, HasSubstr("name=\"bmp58x\" value=\"1\" checked>"));
    EXPECT_THAT(page, HasSubstr("name=\"sht45\" value=\"1\" checked>"));
    EXPECT_THAT(page, HasSubstr("name=\"sensor_form\""));
    EXPECT_THAT(page, HasSubstr("name=\"mqtt_cfg\" value=\"1\" checked>"));
    EXPECT_THAT(page, HasSubstr("<option value=\"min\" selected>"));
}

// --- Light sensor and microphone (revision 2.0) ----------------------------------------------------

TEST(ApplyForm, LightSensorSection)
{
    sensors::SensorSettings current;
    auto r = portal::apply_form("light_form=1&veml_interval=30&veml_gain=x0.5&veml_it=200ms", current_net(), {}, {},
                                current);
    ASSERT_TRUE(r.ok());
    EXPECT_FALSE(r.sensors.veml6031);  // unticked
    EXPECT_EQ(r.sensors.veml6031_interval_s, 30);
    EXPECT_EQ(r.sensors.veml6031_gain, sensors::LightGain::X0_5);
    EXPECT_EQ(r.sensors.veml6031_integration, sensors::LightIntegration::Ms200);
    r = portal::apply_form("light_form=1&veml=1", current_net(), {}, {}, current);
    EXPECT_TRUE(r.sensors.veml6031);
    // A page without the section (another board's) keeps everything.
    r = portal::apply_form("sensor_form=1&sht45=1", current_net(), {}, {}, current);
    ASSERT_TRUE(r.ok());
    EXPECT_TRUE(r.sensors.veml6031);
    EXPECT_EQ(r.sensors.veml6031_interval_s, 5);
    for (const char *body : {"veml_interval=0", "veml_interval=3601", "veml_interval=x"}) {
        EXPECT_TRUE(has_error(portal::apply_form(body, current_net(), {}), portal::field::kLightInterval)) << body;
    }
    EXPECT_TRUE(has_error(portal::apply_form("veml_gain=x4", current_net(), {}), portal::field::kLightGain));
    EXPECT_TRUE(has_error(portal::apply_form("veml_it=1s", current_net(), {}), portal::field::kLightIntegration));
}

TEST(ApplyForm, MicrophoneSection)
{
    sensors::SensorSettings current;
    auto r = portal::apply_form("mic_form=1&mic=1&mic_rate=48000&mic_offset=-3.5", current_net(), {}, {}, current);
    ASSERT_TRUE(r.ok());
    EXPECT_TRUE(r.sensors.ics43434);
    EXPECT_EQ(r.sensors.ics43434_rate_hz, 48000);
    EXPECT_EQ(r.sensors.ics43434_offset_tenths_db, -35);
    r = portal::apply_form("mic_offset=2%2C5", current_net(), {}, {}, current);  // "2,5"
    ASSERT_TRUE(r.ok());
    EXPECT_EQ(r.sensors.ics43434_offset_tenths_db, 25);
    r = portal::apply_form("mic_form=1&mic_rate=16000", current_net(), {}, {}, current);
    EXPECT_FALSE(r.sensors.ics43434);  // unticked
    r = portal::apply_form("sensor_form=1", current_net(), {}, {}, current);  // another board's page
    EXPECT_TRUE(r.sensors.ics43434);
    for (const char *body : {"mic_offset=20.1", "mic_offset=-21", "mic_offset=1.25", "mic_offset=", "mic_offset=loud"}) {
        EXPECT_TRUE(has_error(portal::apply_form(body, current_net(), {}), portal::field::kMicOffset)) << body;
    }
    EXPECT_TRUE(has_error(portal::apply_form("mic_rate=44100", current_net(), {}), portal::field::kMicRate));
}

TEST(SettingsPage, LightAndMicrophoneSectionsOnlyOnABoardWithThem)
{
    portal::PageModel m;
    m.device_id = "climasense-abc123";
    sensors::SensorSettings s;
    s.ics43434_rate_hz = 48000;
    s.ics43434_offset_tenths_db = -35;
    s.veml6031_gain = sensors::LightGain::X1;
    m.sensors = &s;
    std::string page = portal::render_settings_page(m);
    EXPECT_THAT(page, Not(HasSubstr("VEML6031X00")));
    EXPECT_THAT(page, Not(HasSubstr("ICS-43434")));
    EXPECT_THAT(page, Not(HasSubstr("light_form")));
    EXPECT_THAT(page, Not(HasSubstr("mic_form")));

    m.light_sensor = true;
    m.microphone = true;
    page = portal::render_settings_page(m);
    EXPECT_THAT(page, HasSubstr("<h2>Light (VEML6031X00)</h2>"));
    EXPECT_THAT(page, HasSubstr("<h2>Sound level (ICS-43434)</h2>"));
    EXPECT_THAT(page, HasSubstr("name=\"light_form\""));
    EXPECT_THAT(page, HasSubstr("name=\"mic_form\""));
    EXPECT_THAT(page, HasSubstr("name=\"veml\" value=\"1\" checked>"));
    EXPECT_THAT(page, HasSubstr("name=\"veml_interval\" id=\"veml_interval\" value=\"5\""));
    EXPECT_THAT(page, HasSubstr("<option value=\"x1\" selected>"));
    EXPECT_THAT(page, HasSubstr("<option value=\"48000\" selected>"));
    EXPECT_THAT(page, HasSubstr("name=\"mic_offset\" id=\"mic_offset\" value=\"-3.5\""));
    // Inside the settings form.
    EXPECT_LT(page.find("name=\"mic_offset\""), page.find("id=\"save\""));
}

// --- The display's section -------------------------------------------------------------------------

TEST(ApplyForm, DisplayRefresh)
{
    settings::DeviceSettings device;
    device.display_refresh_s = 120;
    auto r = portal::apply_form("disp_refresh=300", current_net(), device);
    ASSERT_TRUE(r.ok());
    EXPECT_EQ(r.device.display_refresh_s, 300);
    // The page of a board without a display does not send the field: the stored value stays.
    r = portal::apply_form("device_form=1&name=x&led=1", current_net(), device);
    ASSERT_TRUE(r.ok());
    EXPECT_EQ(r.device.display_refresh_s, 120);
    for (const char *body : {"disp_refresh=9", "disp_refresh=3601", "disp_refresh=", "disp_refresh=a+minute",
                             "disp_refresh=%zz"}) {
        r = portal::apply_form(body, current_net(), device);
        EXPECT_TRUE(has_error(r, portal::field::kDisplayRefresh)) << body;
        EXPECT_EQ(r.device.display_refresh_s, 120) << body;
    }
}

TEST(SettingsPage, DisplaySectionOnlyOnABoardWithADisplay)
{
    portal::PageModel m;
    m.device_id = "climasense-abc123";
    settings::DeviceSettings device;
    device.display_refresh_s = 120;
    m.device = &device;
    std::string page = portal::render_settings_page(m);
    EXPECT_THAT(page, Not(HasSubstr("<h2>Display</h2>")));
    EXPECT_THAT(page, Not(HasSubstr("disp_refresh")));

    m.display = true;
    page = portal::render_settings_page(m);
    EXPECT_THAT(page, HasSubstr("<h2>Display</h2>"));
    EXPECT_THAT(page, HasSubstr("name=\"disp_refresh\" id=\"disp_refresh\" value=\"120\""));
    // Inside the settings form, so that "Save and restart" sends it.
    EXPECT_LT(page.find("name=\"disp_refresh\""), page.find("id=\"save\""));
    EXPECT_GT(page.find("name=\"disp_refresh\""), page.find("name=\"device_form\""));
}

TEST(SettingsPage, AWeakChargerIsNamedAndCanBeTriedAgain)
{
    portal::PageModel m;
    EXPECT_THAT(portal::render_settings_page(m), Not(HasSubstr("loads_retry")));
    m.loads_left_out = "radar";
    const std::string page = portal::render_settings_page(m);
    EXPECT_THAT(page, HasSubstr("<h2>Charger too weak</h2>"));
    EXPECT_THAT(page, HasSubstr("Left out because of it: radar."));
    EXPECT_THAT(page, HasSubstr("name=\"loads_retry\" value=\"1\">"));  // not ticked
    m.loads_left_out = "none";  // only a sag: nothing to try again
    EXPECT_THAT(portal::render_settings_page(m), HasSubstr("<h2>Charger too weak</h2>"));
    EXPECT_THAT(portal::render_settings_page(m), Not(HasSubstr("loads_retry")));
    EXPECT_FALSE(portal::apply_form("device_form=1", current_net(), {}).retry_loads);
    EXPECT_TRUE(portal::apply_form("loads_retry=1", current_net(), {}).retry_loads);
}

TEST(SettingsPage, ARememberedPanelCanBeForgottenAlsoAfterItWasGivenUp)
{
    portal::PageModel m;
    m.display = true;
    EXPECT_THAT(portal::render_settings_page(m), Not(HasSubstr("panel_forget")));
    m.panel_remembered = true;
    std::string page = portal::render_settings_page(m);
    EXPECT_THAT(page, HasSubstr("name=\"panel_forget\" value=\"1\">"));  // not ticked
    EXPECT_THAT(page, HasSubstr("disp_refresh"));
    m.display = false;
    page = portal::render_settings_page(m);
    EXPECT_THAT(page, HasSubstr("<h2>Display</h2>"));
    EXPECT_THAT(page, HasSubstr("name=\"panel_forget\" value=\"1\">"));
    EXPECT_THAT(page, Not(HasSubstr("disp_refresh")));
    EXPECT_THAT(page, Not(HasSubstr("unplug the unit and find the cause")));  // only switched off
    m.display_failed = true;
    EXPECT_THAT(portal::render_settings_page(m), HasSubstr("unplug the unit and find the cause"));

    EXPECT_FALSE(portal::apply_form("device_form=1", current_net(), {}).forget_panel);
    EXPECT_TRUE(portal::apply_form("panel_forget=1", current_net(), {}).forget_panel);
}

// --- The radar on any USB supply (risk review, 2026-12-09) -----------------------------------------

TEST(ApplyForm, DedicatedUsbACountsOnlyWithItsMarker)
{
    settings::DeviceSettings device;
    auto r = portal::apply_form("device_form=1&led=1&charger_form=1&dedicated_usb_a=1", current_net(), device);
    ASSERT_TRUE(r.ok());
    EXPECT_TRUE(r.device.dedicated_usb_a);
    // Unticked on a page with the checkbox: off.
    r = portal::apply_form("device_form=1&led=1&charger_form=1", current_net(), r.device);
    ASSERT_TRUE(r.ok());
    EXPECT_FALSE(r.device.dedicated_usb_a);
    // The page of a board without the radar's switch sends neither: the stored value stays.
    device.dedicated_usb_a = true;
    r = portal::apply_form("device_form=1&led=1", current_net(), device);
    ASSERT_TRUE(r.ok());
    EXPECT_TRUE(r.device.dedicated_usb_a);
}

TEST(ApplyForm, RadarInstalledCountsOnlyWithItsMarker)
{
    settings::DeviceSettings device;
    EXPECT_FALSE(device.radar_installed);  // no radar unless somebody says so
    const auto fitted = portal::apply_form("charger_form=1&radar_installed=1", current_net(), device);
    ASSERT_TRUE(fitted.ok());
    EXPECT_TRUE(fitted.device.radar_installed);
    EXPECT_FALSE(fitted.device.dedicated_usb_a);
    // The page of a board without the connector leaves it; unticked on one with it: off.
    EXPECT_TRUE(portal::apply_form("device_form=1", current_net(), fitted.device).device.radar_installed);
    EXPECT_FALSE(portal::apply_form("charger_form=1", current_net(), fitted.device).device.radar_installed);
}

TEST(SettingsPage, InputLimitOnlyOnABoardThatReadsItsCurrent)
{
    portal::PageModel m;
    EXPECT_THAT(portal::render_settings_page(m), Not(HasSubstr("input_limit")));
    m.input_current = true;
    settings::DeviceSettings device;
    device.input_limit_ma = 900;
    m.device = &device;
    const std::string page = portal::render_settings_page(m);
    EXPECT_THAT(page, HasSubstr("name=\"input_limit\""));
    EXPECT_THAT(page, HasSubstr("value=\"900\""));

    EXPECT_EQ(portal::apply_form("input_limit=500", current_net(), device).device.input_limit_ma, 500);
    EXPECT_EQ(portal::apply_form("device_form=1", current_net(), device).device.input_limit_ma, 900);
    for (const char *body : {"input_limit=499", "input_limit=1101", "input_limit=", "input_limit=1A", "input_limit=%"}) {
        EXPECT_FALSE(portal::apply_form(body, current_net(), device).ok()) << body;
    }
}

TEST(SettingsPage, SensorSupplyIsReleasedOnlyByItsOwnTick)
{
    portal::PageModel m;
    EXPECT_THAT(portal::render_settings_page(m), Not(HasSubstr("sens_release")));
    m.sensor_latch = board::explain(board::SensorLatch::GasSilent);
    const std::string page = portal::render_settings_page(m);
    EXPECT_THAT(page, HasSubstr("name=\"sens_release\""));
    EXPECT_THAT(page, HasSubstr("the gas sensor stopped answering"));
    EXPECT_THAT(page, Not(HasSubstr("name=\"sens_release\" value=\"1\" checked")));

    EXPECT_FALSE(portal::apply_form("device_form=1&led=1", current_net(), {}).release_sensors);
    EXPECT_FALSE(portal::apply_form("sens_release=0", current_net(), {}).release_sensors);
    EXPECT_TRUE(portal::apply_form("sens_release=1", current_net(), {}).release_sensors);
}

TEST(SettingsPage, RadarCheckboxOnlyOnABoardWithTheRadarSwitch)
{
    portal::PageModel m;
    m.device_id = "climasense-abc123";
    settings::DeviceSettings device;
    m.device = &device;
    std::string page = portal::render_settings_page(m);
    EXPECT_THAT(page, Not(HasSubstr("charger_form")));
    EXPECT_THAT(page, Not(HasSubstr("dedicated_usb_a")));
    EXPECT_THAT(page, Not(HasSubstr("radar_installed")));

    m.radar = true;
    page = portal::render_settings_page(m);
    EXPECT_THAT(page, HasSubstr("name=\"charger_form\""));
    EXPECT_THAT(page, HasSubstr("name=\"radar_installed\" value=\"1\">"));  // off by default: not ticked
    EXPECT_THAT(page, HasSubstr("name=\"dedicated_usb_a\" value=\"1\">"));  // off by default: not ticked
    device.dedicated_usb_a = true;
    device.radar_installed = true;
    page = portal::render_settings_page(m);
    EXPECT_THAT(page, HasSubstr("name=\"radar_installed\" value=\"1\" checked>"));
    EXPECT_THAT(page, HasSubstr("name=\"dedicated_usb_a\" value=\"1\" checked>"));
    // In the device section, inside the settings form.
    EXPECT_GT(page.find("name=\"dedicated_usb_a\""), page.find("name=\"device_form\""));
    EXPECT_LT(page.find("name=\"dedicated_usb_a\""), page.find("id=\"save\""));
}

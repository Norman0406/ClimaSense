#include <string>
#include <string_view>

#include <gmock/gmock.h>
#include <gtest/gtest.h>

#include "settings/remote_config.h"

using settings::AllSettings;
using settings::JsonValue;
using ::testing::ElementsAre;
using ::testing::HasSubstr;
using ::testing::Not;

namespace {

constexpr std::string_view kId = "climasense-2d5f44";
constexpr settings::BoardFeatures kDisplay{.display = true, .light_sensor = false, .microphone = false};
constexpr settings::BoardFeatures kRev2{.display = true, .light_sensor = true, .microphone = true, .radar = true};

AllSettings current()
{
    AllSettings s;
    s.net.ssid.set("home");
    s.net.password.set("old-password");
    s.net.country.set("CH");
    s.net.sntp_server.set("pool.ntp.org");
    s.net.timezone.set("CET-1CEST,M3.5.0,M10.5.0/3");
    s.device.name.set("Büro");
    s.mqtt.host.set("mqtt.lan");
    return s;
}

bool has_error(const settings::ConfigChange &c, std::string_view field)
{
    for (const auto &e : c.errors) {
        if (e.field == field) {
            return true;
        }
    }
    return false;
}

}  // namespace

// --- The JSON object ------------------------------------------------------------------------------

TEST(FlatJson, ReadsStringsNumbersBooleansAndNull)
{
    const auto r = settings::parse_flat_object(R"( { "a" : "x\"y\\z\n", "b": -12, "c": true, "d": false, "e": null } )");
    ASSERT_TRUE(r) << r.error();
    ASSERT_EQ(r->size(), 5u);
    EXPECT_EQ((*r)[0].key, "a");
    EXPECT_EQ((*r)[0].value.text, "x\"y\\z\n");
    EXPECT_EQ((*r)[1].value.type, JsonValue::Type::Integer);
    EXPECT_EQ((*r)[1].value.integer, -12);
    EXPECT_TRUE((*r)[2].value.boolean);
    EXPECT_EQ((*r)[3].value.type, JsonValue::Type::Bool);
    EXPECT_FALSE((*r)[3].value.boolean);
    EXPECT_EQ((*r)[4].value.type, JsonValue::Type::Null);
}

TEST(FlatJson, UnicodeEscapesBecomeUtf8)
{
    const auto r = settings::parse_flat_object(R"({"n":"B\u00fcro \ud83d\ude00"})");
    ASSERT_TRUE(r) << r.error();
    EXPECT_EQ((*r)[0].value.text, "B\xC3\xBCro \xF0\x9F\x98\x80");
    EXPECT_FALSE(settings::parse_flat_object(R"({"n":"\ude00"})"));  // a lone second half
    EXPECT_FALSE(settings::parse_flat_object(R"({"n":"\ud83d"})"));  // a lone first half
}

TEST(FlatJson, DecimalsAreKeptAsWritten)
{
    const auto r = settings::parse_flat_object(R"({"a":-3.5,"b":0.25,"c":12})");
    ASSERT_TRUE(r) << r.error();
    EXPECT_EQ((*r)[0].value.type, JsonValue::Type::Decimal);
    EXPECT_EQ((*r)[0].value.text, "-3.5");
    EXPECT_EQ((*r)[1].value.text, "0.25");
    EXPECT_EQ((*r)[2].value.type, JsonValue::Type::Integer);
}

TEST(FlatJson, EmptyObjectIsFine)
{
    const auto r = settings::parse_flat_object("{}");
    ASSERT_TRUE(r);
    EXPECT_TRUE(r->empty());
}

TEST(FlatJson, RefusesWhatItDoesNotRead)
{
    for (const char *text : {"", "[]", "{", "{\"a\":1,}", "{\"a\":1} x", "{\"a\":{}}", "{\"a\":[1]}", "{\"a\":1.}", "{\"a\":1.5e3}", "{\"a\":.5}",
                             "{\"a\":1e3}", "{\"a\":01}", "{\"a\":tru}", "{a:1}", "{\"a\":\"x\ty\"}", "{\"a\":\"\\q\"}",
                             "{\"a\":1,\"a\":2}", "{\"a\":\"open"}) {
        EXPECT_FALSE(settings::parse_flat_object(text)) << text;
    }
}

TEST(FlatJson, RefusesAnOverlongMessage)
{
    const std::string text = "{\"name\":\"" + std::string(settings::kMaxConfigBytes, 'a') + "\"}";
    EXPECT_FALSE(settings::parse_flat_object(text));
}

// --- Applying a command -----------------------------------------------------------------------------

TEST(ApplyConfig, ChangesOnlyTheFieldsSentAndListsThem)
{
    const auto c = settings::apply_config(R"({"scd41":"periodic","sgp41":false,"status_led":true})", current(), kId);
    ASSERT_TRUE(c.ok());
    EXPECT_EQ(c.value.sensors.scd41, sensors::Scd41Mode::Periodic);
    EXPECT_FALSE(c.value.sensors.sgp41);
    EXPECT_TRUE(c.value.sensors.bmp58x);
    EXPECT_THAT(c.changed, ElementsAre("scd41", "sgp41"));  // the LED was on already
    EXPECT_TRUE(c.sensors_changed);
    EXPECT_FALSE(c.device_changed);
    EXPECT_FALSE(c.net_changed);
    EXPECT_FALSE(c.mqtt_changed);
}

TEST(ApplyConfig, ThePressureSensorsOldNameIsAccepted)
{
    const auto c = settings::apply_config(R"({"bmp580":false})", current(), kId);  // its name until 2026-12-08
    ASSERT_TRUE(c.ok());
    EXPECT_FALSE(c.value.sensors.bmp58x);
    EXPECT_THAT(c.changed, ElementsAre("bmp58x"));
}

TEST(ApplyConfig, EveryFieldACommandMaySet)
{
    const auto c = settings::apply_config(
        R"({"name":"Office","status_led":false,"tag_scan":false,"mqtt_config":false,"interval_s":60,)"
        R"("ha_discovery":true,"ha_prefix":"ha","sntp_server":"time.lan","timezone":"UTC0",)"
        R"("wifi_power_save":"off","sht45":false,"scd41":"periodic","sgp41":false,"bmp58x":false})",
        current(), kId);
    ASSERT_TRUE(c.ok()) << c.errors.front().field << " " << c.errors.front().message;
    EXPECT_EQ(c.value.device.name.view(), "Office");
    EXPECT_FALSE(c.value.device.mqtt_config);
    EXPECT_EQ(c.value.mqtt.publish_interval_s, 60);
    EXPECT_EQ(c.value.mqtt.ha_prefix.view(), "ha");
    EXPECT_EQ(c.value.net.timezone.view(), "UTC0");
    EXPECT_EQ(c.value.net.power_save, net::PowerSave::Off);
    EXPECT_EQ(c.value.sensors.scd41, sensors::Scd41Mode::Periodic);
    EXPECT_FALSE(c.value.sensors.sht45);
    EXPECT_EQ(c.changed.size(), 14u);
    EXPECT_TRUE(c.net_changed && c.device_changed && c.mqtt_changed && c.sensors_changed);
}

TEST(ApplyConfig, OneWrongFieldChangesNothing)
{
    const auto c = settings::apply_config(R"({"scd41":"periodic","interval_s":2})", current(), kId);
    EXPECT_FALSE(c.ok());
    EXPECT_TRUE(has_error(c, "interval_s"));
    EXPECT_EQ(c.value.sensors.scd41, sensors::Scd41Mode::LowPower);
    EXPECT_TRUE(c.changed.empty());
}

TEST(ApplyConfig, WrongTypesAndValuesAreNamed)
{
    const auto c = settings::apply_config(
        R"({"sgp41":"no","interval_s":"15","scd41":"fast","wifi_power_save":1,"colour":"red"})", current(), kId);
    EXPECT_TRUE(has_error(c, "sgp41"));
    EXPECT_TRUE(has_error(c, "interval_s"));
    EXPECT_TRUE(has_error(c, "scd41"));
    EXPECT_TRUE(has_error(c, "wifi_power_save"));
    EXPECT_TRUE(has_error(c, "colour"));
}

TEST(ApplyConfig, WifiAndBrokerOnlyInThePortal)
{
    for (const char *json : {R"({"wifi_ssid":"other"})", R"({"wifi_password":"secret123"})", R"({"wifi_country":"DE"})",
                             R"({"mqtt_host":"evil.lan"})", R"({"mqtt_port":1884})", R"({"mqtt_user":"x"})",
                             R"({"mqtt_password":"x"})", R"({"base_topic":"other"})", R"({"wifi_password_set":false})"}) {
        const auto c = settings::apply_config(json, current(), kId);
        EXPECT_FALSE(c.ok()) << json;
        EXPECT_THAT(c.errors.front().message, HasSubstr("setup portal")) << json;
    }
}

TEST(ApplyConfig, TheReportCanBeSentBackAsItIs)
{
    const AllSettings s = current();
    const std::string report = settings::config_json(s, kId);
    const auto c = settings::apply_config(report, s, kId);
    ASSERT_TRUE(c.ok()) << c.errors.front().field << " " << c.errors.front().message;
    EXPECT_TRUE(c.changed.empty());
}

TEST(ApplyConfig, AReportOfAnotherBoardIsRefused)
{
    const auto c = settings::apply_config(R"({"id":"climasense-2e98d4","sgp41":false})", current(), kId);
    EXPECT_TRUE(has_error(c, "id"));
}

TEST(ApplyConfig, RadioOnWithTheBluetoothScanIsRefused)
{
    const auto c = settings::apply_config(R"({"wifi_power_save":"off"})", current(), kId);  // tag scan on
    EXPECT_TRUE(has_error(c, "wifi_power_save"));
    EXPECT_TRUE(settings::apply_config(R"({"wifi_power_save":"off","tag_scan":false})", current(), kId).ok());
}

TEST(ApplyConfig, NotJsonIsOneError)
{
    const auto c = settings::apply_config("periodic", current(), kId);
    ASSERT_EQ(c.errors.size(), 1u);
    EXPECT_TRUE(c.errors.front().field.empty());
}

// --- Messages --------------------------------------------------------------------------------------

TEST(ConfigReport, CarriesTheSettingsButNoPassword)
{
    const std::string json = settings::config_json(current(), kId);
    EXPECT_THAT(json, HasSubstr(R"({"id":"climasense-2d5f44","name":"Büro","status_led":true,)"));
    EXPECT_THAT(json, HasSubstr(R"("sht45":true,"scd41":"low_power","scd41_interval_s":15,"sgp41":true,"bmp58x":true,)"));
    EXPECT_THAT(json, HasSubstr(R"("wifi_power_save":"min")"));
    EXPECT_THAT(json, HasSubstr(R"("wifi_ssid":"home","wifi_password_set":true,)"));
    EXPECT_THAT(json, HasSubstr(R"("mqtt_host":"mqtt.lan","mqtt_port":1883,"mqtt_user":"","mqtt_password_set":false,)"));
    EXPECT_THAT(json, Not(HasSubstr("old-password")));
}

TEST(ConfigResult, Shapes)
{
    const std::string changed[] = {"scd41", "sgp41"};
    EXPECT_EQ(settings::config_result_json("applied", changed, {}),
              R"({"result":"applied","changed":["scd41","sgp41"],"restart":true})");
    EXPECT_EQ(settings::config_result_json("unchanged", {}, {}), R"({"result":"unchanged"})");
    const settings::ConfigError errors[] = {{"scd41", "must be \"off\""}, {"", "not valid"}};
    EXPECT_EQ(settings::config_result_json("refused", {}, errors),
              R"({"result":"refused","errors":[{"field":"scd41","message":"must be \"off\""},{"message":"not valid"}]})");
    EXPECT_EQ(settings::config_result_json("refused", {}, {}, "the setup portal is open"),
              R"({"result":"refused","detail":"the setup portal is open"})");
}

TEST(ApplyConfig, StateMessageSwitch)
{
    EXPECT_THAT(settings::config_json(current(), kId), HasSubstr(R"("interval_s":15,"state_message":false,)"));
    const auto c = settings::apply_config(R"({"state_message":true})", current(), kId);
    ASSERT_TRUE(c.ok());
    EXPECT_TRUE(c.value.mqtt.state_message);
    EXPECT_TRUE(c.mqtt_changed);
    EXPECT_THAT(c.changed, ElementsAre("state_message"));
    EXPECT_TRUE(has_error(settings::apply_config(R"({"state_message":"off"})", current(), kId), "state_message"));
}

TEST(ApplyConfig, Co2Interval)
{
    const auto c = settings::apply_config(R"({"scd41_interval_s":60})", current(), kId);
    ASSERT_TRUE(c.ok());
    EXPECT_EQ(c.value.sensors.scd41_interval_s, 60);
    EXPECT_THAT(c.changed, ElementsAre("scd41_interval_s"));
    EXPECT_TRUE(has_error(settings::apply_config(R"({"scd41_interval_s":5})", current(), kId), "scd41_interval_s"));
    EXPECT_THAT(settings::config_json(current(), kId), HasSubstr(R"("scd41":"low_power","scd41_interval_s":15,)"));
}

TEST(ApplyConfig, DisplayRefreshOnlyOnABoardWithADisplay)
{
    // With a display: taken, checked and listed like the other intervals.
    const auto c = settings::apply_config(R"({"display_refresh_s":300})", current(), kId, kDisplay);
    ASSERT_TRUE(c.ok());
    EXPECT_EQ(c.value.device.display_refresh_s, 300);
    EXPECT_THAT(c.changed, ElementsAre("display_refresh_s"));
    EXPECT_TRUE(c.device_changed);
    EXPECT_FALSE(c.mqtt_changed);
    EXPECT_TRUE(has_error(settings::apply_config(R"({"display_refresh_s":5})", current(), kId, kDisplay), "display_refresh_s"));
    EXPECT_TRUE(has_error(settings::apply_config(R"({"display_refresh_s":3601})", current(), kId, kDisplay), "display_refresh_s"));
    EXPECT_TRUE(has_error(settings::apply_config(R"({"display_refresh_s":"60"})", current(), kId, kDisplay), "display_refresh_s"));
    const auto same = settings::apply_config(R"({"display_refresh_s":180})", current(), kId, kDisplay);
    EXPECT_TRUE(same.ok());
    EXPECT_TRUE(same.changed.empty());

    // Without: refused, also with the value it has, and nothing else of the command is applied.
    const auto none = settings::apply_config(R"({"display_refresh_s":60,"sgp41":false})", current(), kId);
    EXPECT_TRUE(has_error(none, "display_refresh_s"));
    EXPECT_TRUE(none.value.sensors.sgp41);
}

TEST(ApplyConfig, TryingAllLoadsAgain)
{
    constexpr settings::BoardFeatures kWeak{.radar = true, .loads_left_out = true};
    const auto c = settings::apply_config(R"({"retry_loads":true})", current(), kId, kWeak);
    ASSERT_TRUE(c.ok());
    EXPECT_TRUE(c.retry_loads);
    EXPECT_THAT(c.changed, ElementsAre("retry_loads"));
    EXPECT_FALSE(c.device_changed);
    EXPECT_FALSE(settings::apply_config(R"({"retry_loads":true,"interval_s":0})", current(), kId, kWeak).retry_loads);

    // Nothing left out: no restart. Another board: refused.
    const auto none = settings::apply_config(R"({"retry_loads":true})", current(), kId, {.radar = true});
    EXPECT_TRUE(none.ok());
    EXPECT_TRUE(none.changed.empty());
    EXPECT_TRUE(has_error(settings::apply_config(R"({"retry_loads":true})", current(), kId), "retry_loads"));
}

TEST(ApplyConfig, ForgettingThePanel)
{
    // Also with the display given up (display = false): that is when it is needed.
    constexpr settings::BoardFeatures kKnown{.panel = true, .panel_remembered = true};
    const auto c = settings::apply_config(R"({"forget_panel":true})", current(), kId, kKnown);
    ASSERT_TRUE(c.ok());
    EXPECT_TRUE(c.forget_panel);
    EXPECT_THAT(c.changed, ElementsAre("forget_panel"));
    EXPECT_FALSE(c.device_changed);
    EXPECT_FALSE(settings::apply_config(R"({"forget_panel":false})", current(), kId, kKnown).forget_panel);
    EXPECT_FALSE(settings::apply_config("{}", current(), kId, kKnown).forget_panel);
    EXPECT_TRUE(has_error(settings::apply_config(R"({"forget_panel":1})", current(), kId, kKnown), "forget_panel"));

    // One wrong field: nothing is done.
    const auto bad = settings::apply_config(R"({"forget_panel":true,"interval_s":0})", current(), kId, kKnown);
    EXPECT_FALSE(bad.ok());
    EXPECT_FALSE(bad.forget_panel);

    // Nothing remembered: nothing changes, so no restart. No display lines: refused.
    const auto none = settings::apply_config(R"({"forget_panel":true})", current(), kId, {.panel = true});
    EXPECT_TRUE(none.ok());
    EXPECT_FALSE(none.forget_panel);
    EXPECT_TRUE(none.changed.empty());
    EXPECT_TRUE(has_error(settings::apply_config(R"({"forget_panel":true})", current(), kId), "forget_panel"));
    EXPECT_THAT(settings::config_json(current(), kId, kKnown), Not(HasSubstr("panel")));
}

TEST(ApplyConfig, DedicatedUsbAOnlyOnABoardWithTheRadarSwitch)
{
    // With the switch: only the portal changes it, in either direction, and a refused command changes
    // nothing else. Carried unchanged it is accepted, so the report can be sent back.
    AllSettings was_on = current();
    was_on.device.dedicated_usb_a = true;
    for (const bool stored : {false, true}) {
        const AllSettings now = stored ? was_on : current();
        const char *const change =
            stored ? R"({"dedicated_usb_a":false,"sgp41":false})" : R"({"dedicated_usb_a":true,"sgp41":false})";
        const auto refused = settings::apply_config(change, now, kId, kRev2);
        EXPECT_TRUE(has_error(refused, "dedicated_usb_a"));
        EXPECT_EQ(refused.value.device.dedicated_usb_a, stored);
        EXPECT_TRUE(refused.value.sensors.sgp41);
        const char *const same =
            stored ? R"({"dedicated_usb_a":true,"sgp41":false})" : R"({"dedicated_usb_a":false,"sgp41":false})";
        const auto accepted = settings::apply_config(same, now, kId, kRev2);
        ASSERT_TRUE(accepted.ok());
        EXPECT_EQ(accepted.value.device.dedicated_usb_a, stored);
        EXPECT_THAT(accepted.changed, ElementsAre("sgp41"));
        EXPECT_FALSE(accepted.device_changed);
        const auto report = settings::apply_config(settings::config_json(now, kId, kRev2), now, kId, kRev2);
        EXPECT_TRUE(report.ok());
        EXPECT_TRUE(report.changed.empty());
    }
    EXPECT_TRUE(has_error(settings::apply_config(R"({"dedicated_usb_a":"yes"})", current(), kId, kRev2),
                          "dedicated_usb_a"));

    // Without (revision 1.0, or a board with a display but no radar switch): refused, and nothing else
    // of the command is applied.
    for (const settings::BoardFeatures f : {settings::BoardFeatures{}, kDisplay}) {
        const auto none = settings::apply_config(R"({"dedicated_usb_a":false,"sgp41":false})", current(), kId, f);
        EXPECT_TRUE(has_error(none, "dedicated_usb_a"));
        EXPECT_TRUE(none.value.sensors.sgp41);
    }
}

TEST(ConfigReport, RadarInstalledIsOffByDefaultAndOnlyOnRevisionTwo)
{
    const auto on = settings::apply_config(R"({"radar_installed":true})", current(), kId, kRev2);
    ASSERT_TRUE(on.ok());
    EXPECT_TRUE(on.device_changed);
    EXPECT_TRUE(on.value.device.radar_installed);
    EXPECT_THAT(on.changed, ElementsAre("radar_installed"));
    const auto off = settings::apply_config(R"({"radar_installed":false})", on.value, kId, kRev2);
    ASSERT_TRUE(off.ok());
    EXPECT_FALSE(off.value.device.radar_installed);
    EXPECT_TRUE(has_error(settings::apply_config(R"({"radar_installed":1})", current(), kId, kRev2), "radar_installed"));
    EXPECT_TRUE(has_error(settings::apply_config(R"({"radar_installed":true})", current(), kId, kDisplay), "radar_installed"));
    EXPECT_THAT(settings::config_json(current(), kId), Not(HasSubstr("radar_installed")));
}

TEST(ConfigReport, DedicatedUsbAOnlyOnABoardWithTheRadarSwitch)
{
    EXPECT_THAT(settings::config_json(current(), kId), Not(HasSubstr("dedicated_usb_a")));
    EXPECT_THAT(settings::config_json(current(), kId, kDisplay), Not(HasSubstr("dedicated_usb_a")));
    const std::string with = settings::config_json(current(), kId, kRev2);
    EXPECT_THAT(with, HasSubstr(R"("display_refresh_s":180,"radar_installed":false,"dedicated_usb_a":false,"interval_s":)"));
    EXPECT_TRUE(settings::apply_config(with, current(), kId, kRev2).ok());
    EXPECT_TRUE(settings::apply_config(with, current(), kId, kRev2).changed.empty());
}

TEST(ApplyConfig, InputLimitOnlyOnABoardThatReadsItsCurrent)
{
    const settings::BoardFeatures reads{.input_current = true};
    const auto c = settings::apply_config(R"({"input_limit_ma":800})", current(), kId, reads);
    ASSERT_TRUE(c.ok());
    EXPECT_EQ(c.value.device.input_limit_ma, 800);
    EXPECT_THAT(c.changed, ElementsAre("input_limit_ma"));
    EXPECT_TRUE(c.device_changed);
    for (const char *json : {R"({"input_limit_ma":499})", R"({"input_limit_ma":1101})", R"({"input_limit_ma":"800"})",
                             R"({"input_limit_ma":66136})"}) {
        EXPECT_TRUE(has_error(settings::apply_config(json, current(), kId, reads), "input_limit_ma")) << json;
    }
    EXPECT_TRUE(has_error(settings::apply_config(R"({"input_limit_ma":800})", current(), kId), "input_limit_ma"));
    EXPECT_THAT(settings::config_json(current(), kId, reads), HasSubstr(R"("input_limit_ma":1100)"));
    EXPECT_THAT(settings::config_json(current(), kId), Not(HasSubstr("input_limit_ma")));
}

TEST(ConfigReport, DisplayRefreshOnlyOnABoardWithADisplay)
{
    EXPECT_THAT(settings::config_json(current(), kId), Not(HasSubstr("display_refresh_s")));
    const std::string with = settings::config_json(current(), kId, kDisplay);
    EXPECT_THAT(with, HasSubstr(R"("mqtt_config":true,"display_refresh_s":180,"interval_s":)"));
    // Either report can be sent back to its board as it is.
    EXPECT_TRUE(settings::apply_config(with, current(), kId, kDisplay).changed.empty());
    EXPECT_TRUE(settings::apply_config(with, current(), kId, kDisplay).ok());
}

// --- Light sensor and microphone (revision 2.0) ----------------------------------------------------

TEST(ApplyConfig, LightSensorSettings)
{
    const auto c = settings::apply_config(
        R"({"veml6031":false,"veml6031_interval_s":30,"veml6031_gain":"x2","veml6031_integration":"400ms"})",
        current(), kId, kRev2);
    ASSERT_TRUE(c.ok());
    EXPECT_FALSE(c.value.sensors.veml6031);
    EXPECT_EQ(c.value.sensors.veml6031_interval_s, 30);
    EXPECT_EQ(c.value.sensors.veml6031_gain, sensors::LightGain::X2);
    EXPECT_EQ(c.value.sensors.veml6031_integration, sensors::LightIntegration::Ms400);
    EXPECT_THAT(c.changed, ElementsAre("veml6031", "veml6031_interval_s", "veml6031_gain", "veml6031_integration"));
    EXPECT_TRUE(c.sensors_changed);

    EXPECT_TRUE(has_error(settings::apply_config(R"({"veml6031_interval_s":0})", current(), kId, kRev2),
                          "veml6031_interval_s"));
    EXPECT_TRUE(has_error(settings::apply_config(R"({"veml6031_interval_s":3601})", current(), kId, kRev2),
                          "veml6031_interval_s"));
    EXPECT_TRUE(has_error(settings::apply_config(R"({"veml6031_gain":"x4"})", current(), kId, kRev2), "veml6031_gain"));
    EXPECT_TRUE(has_error(settings::apply_config(R"({"veml6031_integration":"25ms"})", current(), kId, kRev2),
                          "veml6031_integration"));
    EXPECT_TRUE(has_error(settings::apply_config(R"({"veml6031":"on"})", current(), kId, kRev2), "veml6031"));
}

TEST(ApplyConfig, MicrophoneSettings)
{
    const auto c = settings::apply_config(R"({"ics43434_rate_hz":48000,"ics43434_offset_db":-3.5})", current(), kId,
                                          kRev2);
    ASSERT_TRUE(c.ok());
    EXPECT_EQ(c.value.sensors.ics43434_rate_hz, 48000);
    EXPECT_EQ(c.value.sensors.ics43434_offset_tenths_db, -35);
    EXPECT_THAT(c.changed, ElementsAre("ics43434_rate_hz", "ics43434_offset_db"));

    // Whole numbers are taken too, and the limits are inside.
    EXPECT_EQ(settings::apply_config(R"({"ics43434_offset_db":20})", current(), kId, kRev2).value.sensors
                  .ics43434_offset_tenths_db, 200);
    EXPECT_EQ(settings::apply_config(R"({"ics43434_offset_db":-20.0})", current(), kId, kRev2).value.sensors
                  .ics43434_offset_tenths_db, -200);
    for (const char *json : {R"({"ics43434_offset_db":20.1})", R"({"ics43434_offset_db":-21})",
                             R"({"ics43434_offset_db":1.25})", R"({"ics43434_offset_db":"1.5"})",
                             R"({"ics43434_offset_db":100000})"}) {
        EXPECT_TRUE(has_error(settings::apply_config(json, current(), kId, kRev2), "ics43434_offset_db")) << json;
    }
    EXPECT_TRUE(has_error(settings::apply_config(R"({"ics43434_rate_hz":44100})", current(), kId, kRev2),
                          "ics43434_rate_hz"));
    EXPECT_TRUE(has_error(settings::apply_config(R"({"ics43434_rate_hz":-1})", current(), kId, kRev2),
                          "ics43434_rate_hz"));
    // Values that would wrap to a valid rate if they were narrowed first: 2^32 + 16000, 2^16 + 16000.
    for (const char *json : {R"({"ics43434_rate_hz":4294983296})", R"({"ics43434_rate_hz":81536})"}) {
        EXPECT_TRUE(has_error(settings::apply_config(json, current(), kId, kRev2), "ics43434_rate_hz")) << json;
    }
    const auto off = settings::apply_config(R"({"ics43434":false})", current(), kId, kRev2);
    ASSERT_TRUE(off.ok());
    EXPECT_FALSE(off.value.sensors.ics43434);
}

TEST(ApplyConfig, LightAndMicrophoneOnlyOnABoardWithThem)
{
    // A revision 1.0 board refuses them, also with the value it has, and applies nothing else.
    for (const char *json : {R"({"veml6031":true,"sgp41":false})", R"({"veml6031_gain":"auto","sgp41":false})",
                             R"({"ics43434":true,"sgp41":false})", R"({"ics43434_offset_db":0.0,"sgp41":false})"}) {
        const auto c = settings::apply_config(json, current(), kId);
        EXPECT_FALSE(c.ok()) << json;
        EXPECT_TRUE(c.value.sensors.sgp41) << json;
    }
    const auto light = settings::apply_config(R"({"veml6031_interval_s":5})", current(), kId);
    ASSERT_EQ(light.errors.size(), 1u);
    EXPECT_EQ(light.errors[0].message, "this board has no light sensor");
    const auto mic = settings::apply_config(R"({"ics43434_rate_hz":16000})", current(), kId);
    ASSERT_EQ(mic.errors.size(), 1u);
    EXPECT_EQ(mic.errors[0].message, "this board has no microphone");
    // One without the other.
    const settings::BoardFeatures light_only{.display = false, .light_sensor = true, .microphone = false};
    EXPECT_TRUE(settings::apply_config(R"({"veml6031":false})", current(), kId, light_only).ok());
    EXPECT_FALSE(settings::apply_config(R"({"ics43434":false})", current(), kId, light_only).ok());
}

TEST(ConfigReport, LightAndMicrophoneOnlyOnABoardWithThem)
{
    const std::string without = settings::config_json(current(), kId);
    EXPECT_THAT(without, Not(HasSubstr("veml6031")));
    EXPECT_THAT(without, Not(HasSubstr("ics43434")));

    AllSettings s = current();
    s.sensors.ics43434_offset_tenths_db = -35;
    const std::string with = settings::config_json(s, kId, kRev2);
    EXPECT_THAT(with, HasSubstr(R"("bmp58x":true,"veml6031":true,"veml6031_interval_s":5,"veml6031_gain":"auto",)"
                                R"("veml6031_integration":"auto","ics43434":true,"ics43434_rate_hz":16000,)"
                                R"("ics43434_offset_db":-3.5,"wifi_ssid")"));
    // The report goes back to its board unchanged.
    const auto back = settings::apply_config(with, s, kId, kRev2);
    EXPECT_TRUE(back.ok());
    EXPECT_TRUE(back.changed.empty());
    EXPECT_THAT(settings::config_json(current(), kId, kRev2), HasSubstr(R"("ics43434_offset_db":0.0,)"));
}

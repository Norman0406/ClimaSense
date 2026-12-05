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

TEST(FlatJson, EmptyObjectIsFine)
{
    const auto r = settings::parse_flat_object("{}");
    ASSERT_TRUE(r);
    EXPECT_TRUE(r->empty());
}

TEST(FlatJson, RefusesWhatItDoesNotRead)
{
    for (const char *text : {"", "[]", "{", "{\"a\":1,}", "{\"a\":1} x", "{\"a\":{}}", "{\"a\":[1]}", "{\"a\":1.5}",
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
    EXPECT_TRUE(c.value.sensors.bmp580);
    EXPECT_THAT(c.changed, ElementsAre("scd41", "sgp41"));  // the LED was on already
    EXPECT_TRUE(c.sensors_changed);
    EXPECT_FALSE(c.device_changed);
    EXPECT_FALSE(c.net_changed);
    EXPECT_FALSE(c.mqtt_changed);
}

TEST(ApplyConfig, EveryFieldACommandMaySet)
{
    const auto c = settings::apply_config(
        R"({"name":"Office","status_led":false,"tag_scan":false,"mqtt_config":false,"interval_s":60,)"
        R"("ha_discovery":true,"ha_prefix":"ha","sntp_server":"time.lan","timezone":"UTC0",)"
        R"("wifi_power_save":"off","sht45":false,"scd41":"low_power","sgp41":false,"bmp580":false})",
        current(), kId);
    ASSERT_TRUE(c.ok()) << c.errors.front().field << " " << c.errors.front().message;
    EXPECT_EQ(c.value.device.name.view(), "Office");
    EXPECT_FALSE(c.value.device.mqtt_config);
    EXPECT_EQ(c.value.mqtt.publish_interval_s, 60);
    EXPECT_EQ(c.value.mqtt.ha_prefix.view(), "ha");
    EXPECT_EQ(c.value.net.timezone.view(), "UTC0");
    EXPECT_EQ(c.value.net.power_save, net::PowerSave::Off);
    EXPECT_EQ(c.value.sensors.scd41, sensors::Scd41Mode::LowPower);
    EXPECT_FALSE(c.value.sensors.sht45);
    EXPECT_EQ(c.changed.size(), 14u);
    EXPECT_TRUE(c.net_changed && c.device_changed && c.mqtt_changed && c.sensors_changed);
}

TEST(ApplyConfig, OneWrongFieldChangesNothing)
{
    const auto c = settings::apply_config(R"({"scd41":"periodic","interval_s":2})", current(), kId);
    EXPECT_FALSE(c.ok());
    EXPECT_TRUE(has_error(c, "interval_s"));
    EXPECT_EQ(c.value.sensors.scd41, sensors::Scd41Mode::SingleShot);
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
    EXPECT_THAT(json, HasSubstr(R"("sht45":true,"scd41":"single_shot","scd41_interval_s":300,"sgp41":true,"bmp580":true,)"));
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

TEST(ApplyConfig, Co2Interval)
{
    const auto c = settings::apply_config(R"({"scd41_interval_s":60})", current(), kId);
    ASSERT_TRUE(c.ok());
    EXPECT_EQ(c.value.sensors.scd41_interval_s, 60);
    EXPECT_THAT(c.changed, ElementsAre("scd41_interval_s"));
    EXPECT_TRUE(has_error(settings::apply_config(R"({"scd41_interval_s":5})", current(), kId), "scd41_interval_s"));
    EXPECT_THAT(settings::config_json(current(), kId), HasSubstr(R"("scd41":"single_shot","scd41_interval_s":300,)"));
}

TEST(ApplyConfig, DisplayRefreshOnlyOnABoardWithADisplay)
{
    // With a display: taken, checked and listed like the other intervals.
    const auto c = settings::apply_config(R"({"display_refresh_s":300})", current(), kId, true);
    ASSERT_TRUE(c.ok());
    EXPECT_EQ(c.value.device.display_refresh_s, 300);
    EXPECT_THAT(c.changed, ElementsAre("display_refresh_s"));
    EXPECT_TRUE(c.device_changed);
    EXPECT_FALSE(c.mqtt_changed);
    EXPECT_TRUE(has_error(settings::apply_config(R"({"display_refresh_s":5})", current(), kId, true), "display_refresh_s"));
    EXPECT_TRUE(has_error(settings::apply_config(R"({"display_refresh_s":3601})", current(), kId, true), "display_refresh_s"));
    EXPECT_TRUE(has_error(settings::apply_config(R"({"display_refresh_s":"60"})", current(), kId, true), "display_refresh_s"));
    const auto same = settings::apply_config(R"({"display_refresh_s":60})", current(), kId, true);
    EXPECT_TRUE(same.ok());
    EXPECT_TRUE(same.changed.empty());

    // Without: refused, also with the value it has, and nothing else of the command is applied.
    const auto none = settings::apply_config(R"({"display_refresh_s":60,"sgp41":false})", current(), kId);
    EXPECT_TRUE(has_error(none, "display_refresh_s"));
    EXPECT_TRUE(none.value.sensors.sgp41);
}

TEST(ConfigReport, DisplayRefreshOnlyOnABoardWithADisplay)
{
    EXPECT_THAT(settings::config_json(current(), kId), Not(HasSubstr("display_refresh_s")));
    const std::string with = settings::config_json(current(), kId, true);
    EXPECT_THAT(with, HasSubstr(R"("mqtt_config":true,"display_refresh_s":60,"interval_s":)"));
    // Either report can be sent back to its board as it is.
    EXPECT_TRUE(settings::apply_config(with, current(), kId, true).changed.empty());
    EXPECT_TRUE(settings::apply_config(with, current(), kId, true).ok());
}

#include <algorithm>
#include <optional>
#include <string>
#include <string_view>
#include <utility>

#include <gmock/gmock.h>
#include <gtest/gtest.h>

#include "fake_store.h"
#include "portal/form.h"
#include "portal/page.h"
#include "sensors/snapshot.h"
#include "settings/store.h"
#include "telemetry/mqtt_settings.h"
#include "telemetry/payload.h"

using ::testing::EndsWith;
using ::testing::HasSubstr;
using ::testing::Not;
using telemetry::MqttProblem;
using telemetry::MqttSettings;
using test_support::FakeStore;
namespace key = settings::key;

namespace {

MqttSettings broker()
{
    MqttSettings m;
    m.host.set("mosquitto.local");
    m.username.set("sensor");
    m.password.set("mqtt-secret");
    return m;
}

// A valid network record: the form checks every record, so the MQTT tests need one.
net::NetSettings net_ok()
{
    net::NetSettings n;
    n.country.set("CH");
    n.sntp_server.set("ch.pool.ntp.org");
    n.timezone.set("CET-1CEST,M3.5.0,M10.5.0/3");
    return n;
}

bool has_error(const portal::FormResult &r, std::string_view field)
{
    return std::any_of(r.errors.begin(), r.errors.end(), [&](const portal::FieldError &e) { return e.field == field; });
}

}  // namespace

// --- MQTT settings rules -------------------------------------------------------------------------

TEST(MqttSettings, DefaultsAreValidAndOff)
{
    const MqttSettings m;
    EXPECT_FALSE(telemetry::validate(m));
    EXPECT_FALSE(telemetry::mqtt_configured(m));
    EXPECT_EQ(m.port, 1883);
    EXPECT_EQ(m.base_topic.view(), "climasense");
    EXPECT_EQ(m.ha_prefix.view(), "homeassistant");
    EXPECT_FALSE(m.ha_discovery);
    EXPECT_EQ(m.publish_interval_s, 15);
}

TEST(MqttSettings, PublishIntervalIsFiveSecondsToAnHour)
{
    MqttSettings m = broker();
    for (const uint16_t ok : {5, 15, 60, 3600}) {
        m.publish_interval_s = ok;
        EXPECT_FALSE(telemetry::validate(m)) << ok;
    }
    for (const uint16_t bad : {0, 1, 4, 3601, 65535}) {
        m.publish_interval_s = bad;
        EXPECT_EQ(telemetry::validate(m), MqttProblem::PublishInterval) << bad;
    }
}

TEST(MqttSettings, HostIsAHostNameOrAddress)
{
    MqttSettings m = broker();
    EXPECT_FALSE(telemetry::validate(m));
    m.host.set("192.168.1.10");
    EXPECT_FALSE(telemetry::validate(m));
    m.host.set("mqtt://broker");
    EXPECT_EQ(telemetry::validate(m), MqttProblem::HostCharacters);
    m.host.set("my broker");
    EXPECT_EQ(telemetry::validate(m), MqttProblem::HostCharacters);
}

TEST(MqttSettings, PortZeroAndPasswordWithoutUserAreInvalid)
{
    MqttSettings m = broker();
    m.port = 0;
    EXPECT_EQ(telemetry::validate(m), MqttProblem::Port);
    m = broker();
    m.username.set("");
    EXPECT_EQ(telemetry::validate(m), MqttProblem::PasswordWithoutUser);
}

TEST(MqttSettings, TopicRules)
{
    for (const char *ok : {"climasense", "home/sensors", "a-b_c/d1"}) {
        EXPECT_TRUE(telemetry::valid_topic(ok)) << ok;
    }
    for (const char *bad : {"", "/climasense", "climasense/", "a//b", "a/+/b", "a/#", "with space", "k\xC3\xBC"}) {
        EXPECT_FALSE(telemetry::valid_topic(bad)) << bad;
    }
}

// --- Store ---------------------------------------------------------------------------------------

TEST(MqttStore, PortParsingIsStrict)
{
    EXPECT_EQ(settings::parse_port("1883"), 1883);
    EXPECT_EQ(settings::parse_port("1"), 1);
    EXPECT_EQ(settings::parse_port("65535"), 65535);
    for (const char *bad : {"", "0", "01883", "65536", "-1", "+1", " 1883", "18a3", "123456"}) {
        EXPECT_FALSE(settings::parse_port(bad)) << bad;
    }
}

TEST(MqttStore, RoundTrip)
{
    FakeStore store;
    MqttSettings m = broker();
    m.port = 8883;
    m.ha_discovery = true;
    m.base_topic.set("home/climate");
    m.publish_interval_s = 300;
    m.state_message = true;
    EXPECT_FALSE(settings::save_mqtt(store, m));
    EXPECT_EQ(store.committed[key::kMqttPort], "8883");
    EXPECT_EQ(store.committed[key::kHaDiscovery], "1");
    EXPECT_EQ(store.committed[key::kMqttInterval], "300");
    EXPECT_EQ(store.committed[key::kStateMessage], "1");

    const auto loaded = settings::load_mqtt(store, MqttSettings{});
    EXPECT_FALSE(loaded.rejected);
    EXPECT_EQ(loaded.stored_fields, 9);
    EXPECT_TRUE(loaded.value.state_message);
    EXPECT_EQ(loaded.value.publish_interval_s, 300);
    EXPECT_EQ(loaded.value.host.view(), "mosquitto.local");
    EXPECT_EQ(loaded.value.port, 8883);
    EXPECT_TRUE(loaded.value.ha_discovery);
    EXPECT_EQ(loaded.value.base_topic.view(), "home/climate");
}

TEST(MqttStore, BadStoredPortOrSwitchFallsBackToDefaults)
{
    FakeStore store;
    store.committed[key::kMqttHost] = "broker";
    store.committed[key::kMqttPort] = "99999";
    auto loaded = settings::load_mqtt(store, MqttSettings{});
    EXPECT_TRUE(loaded.rejected);
    EXPECT_TRUE(loaded.value.host.empty());

    store.committed[key::kMqttPort] = "1883";
    store.committed[key::kHaDiscovery] = "yes";
    loaded = settings::load_mqtt(store, MqttSettings{});
    EXPECT_TRUE(loaded.rejected);
}

TEST(MqttStore, SettingsSavedBeforeTheIntervalExistedGetTheDefault)
{
    FakeStore store;
    EXPECT_FALSE(settings::save_mqtt(store, broker()));
    store.committed.erase(key::kMqttInterval);
    MqttSettings defaults;
    defaults.publish_interval_s = 30;  // the build default
    const auto loaded = settings::load_mqtt(store, defaults);
    EXPECT_FALSE(loaded.rejected);
    EXPECT_EQ(loaded.value.host.view(), "mosquitto.local");
    EXPECT_EQ(loaded.value.publish_interval_s, 30);
}

TEST(MqttStore, StateMessageIsOffUntilSwitchedOn)
{
    EXPECT_FALSE(MqttSettings{}.state_message);  // a newly flashed board: diagnostics only
    FakeStore store;
    EXPECT_FALSE(settings::save_mqtt(store, broker()));
    store.committed.erase(key::kStateMessage);  // saved before the switch existed: no migration
    const auto loaded = settings::load_mqtt(store, MqttSettings{});
    EXPECT_FALSE(loaded.rejected);
    EXPECT_EQ(loaded.value.host.view(), "mosquitto.local");
    EXPECT_FALSE(loaded.value.state_message);
}

TEST(MqttStore, BadStoredIntervalFallsBackToDefaults)
{
    for (const char *bad : {"abc", "0", "4", "3601", "015"}) {
        FakeStore store;
        store.committed[key::kMqttHost] = "broker";
        store.committed[key::kMqttInterval] = bad;
        const auto loaded = settings::load_mqtt(store, MqttSettings{});
        EXPECT_TRUE(loaded.rejected) << bad;
        EXPECT_EQ(loaded.value.publish_interval_s, 15) << bad;
    }
}

TEST(MqttStore, InvalidSettingsAreNotWritten)
{
    FakeStore store;
    MqttSettings m = broker();
    m.base_topic.set("a/#");
    EXPECT_EQ(settings::save_mqtt(store, m), settings::SaveError::Invalid);
    EXPECT_EQ(store.writes, 0);
}

TEST(MqttStore, KeysFitNvs)
{
    for (const char *k : {key::kMqttHost, key::kMqttPort, key::kMqttUser, key::kMqttPassword, key::kMqttBaseTopic,
                          key::kHaDiscovery, key::kHaPrefix, key::kMqttInterval, key::kStateMessage}) {
        EXPECT_LE(std::string_view(k).size(), 15u) << k;
    }
}

// --- Snapshot ------------------------------------------------------------------------------------

TEST(Snapshot, MeansRoundHalfAwayFromZero)
{
    sensors::Mean m;
    EXPECT_FALSE(m.value());
    m.add(1);
    m.add(2);
    EXPECT_EQ(m.value(), 2);  // 1.5 -> 2
    sensors::Mean n;
    n.add(-1);
    n.add(-2);
    EXPECT_EQ(n.value(), -2);  // -1.5 -> -2
}

TEST(Snapshot, AveragesTheWindowAndStartsANewOne)
{
    sensors::SnapshotBuilder b;
    b.add_temperature_humidity(22'000, 40'000);
    b.add_temperature_humidity(23'000, 42'000);
    b.add_pressure(96'300'000, 24'000);
    b.add_pressure(96'300'100, 24'500);
    b.add_chip_temperature(31'400);
    b.add_chip_temperature(31'900);
    const auto s = b.take(60);
    EXPECT_EQ(s.temperature_mc, 22'500);
    EXPECT_EQ(s.humidity_mpercent, 41'000);
    EXPECT_EQ(s.pressure_milli_pa, 96'300'050);
    EXPECT_EQ(s.bmp58x_temperature_mc, 24'250);
    EXPECT_EQ(s.chip_temperature_mc, 31'650);
    EXPECT_EQ(s.sht45_samples, 2u);
    EXPECT_EQ(s.bmp58x_samples, 2u);

    const auto next = b.take(120);  // nothing new
    EXPECT_FALSE(next.temperature_mc);
    EXPECT_FALSE(next.pressure_milli_pa);
    EXPECT_FALSE(next.bmp58x_temperature_mc);
    EXPECT_FALSE(next.chip_temperature_mc);
    EXPECT_EQ(next.sht45_samples, 0u);
}

TEST(Snapshot, LightIsAveragedOverTheWindow)
{
    sensors::SnapshotBuilder b;
    const sensors::VemlRange range{false, sensors::VemlGain::X1, sensors::VemlIntegration::Ms100};  // 0.0205 lx
    b.add_light(sensors::to_sample(range, {1'000, 500}));
    b.add_light(sensors::to_sample(range, {3'000, 500}));
    const auto s = b.take(10);
    EXPECT_EQ(s.illuminance_mlx, 41'088u);  // 2000 counts * 0.02054375 lx
    EXPECT_EQ(s.ir_mcounts, 500'000u);      // already the reference range
    EXPECT_EQ(s.ir_ratio_milli, 250u);
    EXPECT_EQ(s.veml6031_samples, 2u);
    const auto next = b.take(20);
    EXPECT_FALSE(next.illuminance_mlx);
    EXPECT_EQ(next.veml6031_samples, 0u);
}

TEST(Snapshot, Co2IsTheMeanOfTheWindowsReadings)
{
    sensors::SnapshotBuilder b;
    // Periodic mode: a value every 5 s, three in a 15 s window.
    EXPECT_TRUE(b.add_co2(800, 23'000, 40'000, 101));
    EXPECT_TRUE(b.add_co2(812, 23'100, 39'700, 106));
    EXPECT_TRUE(b.add_co2(815, 23'200, 39'400, 111));
    const auto s = b.take(115);
    EXPECT_EQ(s.co2_ppm, 809);
    EXPECT_EQ(s.scd41_samples, 3u);
    EXPECT_EQ(s.co2_age_s, 4u);  // of the latest reading
    EXPECT_EQ(s.scd41_temperature_mc, 23'100);
    EXPECT_EQ(s.scd41_humidity_mpercent, 39'700);

    // The next window starts empty: its mean is of its own readings only.
    b.add_co2(900, 23'300, 39'000, 116);
    b.add_co2(901, 23'300, 39'000, 121);
    const auto next = b.take(130);
    EXPECT_EQ(next.co2_ppm, 901);  // 900.5, rounded
    EXPECT_EQ(next.scd41_samples, 2u);
}

TEST(Snapshot, Co2OfAWindowWithoutAReadingIsTheLastOneAgain)
{
    sensors::SnapshotBuilder b;
    b.add_co2(600, 24'000, 40'000, 100);
    b.add_co2(610, 24'200, 39'000, 105);
    EXPECT_EQ(b.take(110).co2_ppm, 605);
    const auto again = b.take(125);  // low-power mode: no value in every second 15 s window
    EXPECT_EQ(again.co2_ppm, 605);
    EXPECT_EQ(again.scd41_samples, 0u);
    EXPECT_EQ(again.co2_age_s, 20u);
    EXPECT_EQ(again.scd41_temperature_mc, 24'100);
    EXPECT_EQ(again.scd41_humidity_mpercent, 39'500);
    b.add_co2(640, 24'300, 38'000, 135);  // one reading in the window, a single shot: the reading itself
    const auto single = b.take(140);
    EXPECT_EQ(single.co2_ppm, 640);
    EXPECT_EQ(single.scd41_samples, 1u);
    EXPECT_EQ(single.scd41_temperature_mc, 24'300);
}

TEST(Snapshot, Co2ReadingOfZeroIsLeftOut)
{
    sensors::SnapshotBuilder b;
    EXPECT_TRUE(b.add_co2(700, 24'000, 40'000, 100));
    EXPECT_FALSE(b.add_co2(0, 30'000, 10'000, 105));
    EXPECT_TRUE(b.add_co2(710, 24'200, 39'800, 110));
    const auto s = b.take(112);
    EXPECT_EQ(s.co2_ppm, 705);
    EXPECT_EQ(s.scd41_samples, 2u);
    EXPECT_EQ(s.scd41_temperature_mc, 24'100);  // its temperature and humidity are left out with it
    EXPECT_EQ(s.scd41_humidity_mpercent, 39'900);
    EXPECT_EQ(s.co2_age_s, 2u);
    // Alone in its window it leaves the value to the last one.
    EXPECT_FALSE(b.add_co2(0, 24'000, 40'000, 115));
    const auto next = b.take(120);
    EXPECT_EQ(next.co2_ppm, 705);
    EXPECT_EQ(next.scd41_samples, 0u);
    EXPECT_EQ(next.co2_age_s, 10u);
    // And before any reading it gives none.
    sensors::SnapshotBuilder fresh;
    EXPECT_FALSE(fresh.add_co2(0, 24'000, 40'000, 5));
    EXPECT_FALSE(fresh.take(10).co2_ppm);
}

TEST(Snapshot, Co2CarriesOverUntilItIsTooOld)
{
    sensors::SnapshotBuilder b;
    b.add_co2(812, 23'180, 39'620, 100);
    const auto first = b.take(160);
    EXPECT_EQ(first.co2_ppm, 812);
    EXPECT_EQ(first.co2_age_s, 60u);
    EXPECT_EQ(first.scd41_samples, 1u);
    EXPECT_EQ(first.scd41_temperature_mc, 23'180);
    EXPECT_EQ(first.scd41_humidity_mpercent, 39'620);
    const auto last = b.take(100 + sensors::SnapshotBuilder::kCo2MaxAgeS);
    EXPECT_EQ(last.co2_ppm, 812);
    EXPECT_EQ(last.scd41_samples, 0u);
    EXPECT_EQ(last.scd41_temperature_mc, 23'180);  // repeated with the CO2 value
    const auto too_old = b.take(101 + sensors::SnapshotBuilder::kCo2MaxAgeS);
    EXPECT_FALSE(too_old.co2_ppm);
    EXPECT_FALSE(too_old.co2_age_s);  // no age without a value
    EXPECT_FALSE(too_old.scd41_temperature_mc);
    EXPECT_FALSE(too_old.scd41_humidity_mpercent);
}

TEST(Snapshot, FailureTotalsAgreeBeforeTheEndOfTheTick)
{
    sensors::SnapshotBuilder b;
    sensors::SensorCounters counters;
    counters.sht45_failures = 4;
    counters.rail_recoveries = 2;
    b.set_counters(counters);
    b.failed_temperature_humidity(5);
    const auto during = b.take(1);
    EXPECT_EQ(during.sht45_failures_last_60, 1u);
    EXPECT_EQ(during.counters.sht45_failures, 5u);
    EXPECT_EQ(during.counters.rail_recoveries, 2u);
    b.set_gas_raw(30000, 15000, sensors::Sgp41::Compensation::MissingHumidity);
    const auto after = b.take(1);
    EXPECT_EQ(after.sgp41_sht45_fallback_total, 1u);
    EXPECT_EQ(after.counters.sht45_failures, 5u);
    counters.sht45_failures = 5;
    b.set_counters(counters);
    EXPECT_EQ(b.take(2).counters, counters);
}

TEST(Snapshot, IntermittentHumidityFailuresExpireByAttemptAcrossPublishes)
{
    sensors::SnapshotBuilder b;
    for (int n = 0; n < 2; ++n) {
        b.failed_temperature_humidity(n + 1);
        for (int i = 0; i < 29; ++i) {
            b.add_temperature_humidity(21'000, 50'000);
        }
        const auto s = b.take(30 * (n + 1));
        EXPECT_EQ(s.sht45_samples, 29u);
        EXPECT_EQ(s.sht45_failures_last_60, static_cast<uint32_t>(n + 1));
    }
    EXPECT_EQ(b.take(900).sht45_failures_last_60, 2u);  // no attempts during a pause
    b.add_temperature_humidity(21'000, 50'000);
    EXPECT_EQ(b.take(901).sht45_failures_last_60, 1u);
    for (int i = 0; i < 61; ++i) {
        b.failed_temperature_humidity(i + 3);
    }
    const auto s = b.take(962);
    EXPECT_EQ(s.sht45_failures_last_60, 60u);
    EXPECT_FALSE(s.temperature_mc);
    EXPECT_FALSE(s.humidity_mpercent);
}

TEST(Snapshot, UncompensatedGasReadingsDistinguishHumidityFailuresFromIntentionalDefaults)
{
    sensors::SnapshotBuilder b;
    using sensors::Sgp41;
    b.failed_temperature_humidity(1);  // no completed gas reading during conditioning
    EXPECT_EQ(b.take(1).sgp41_uncompensated_total, 0u);
    b.set_gas_raw(30000, 15000, Sgp41::compensation(0x8000, 0x6666, true));
    b.set_gas_raw(30000, 15000, Sgp41::compensation(0x8000, 0x6666, false));
    b.set_gas_raw(30000, 15000, Sgp41::compensation(0x8001, 0x6666, false));
    b.set_gas_raw(30000, 15000, Sgp41::compensation(0x8000, 0x6667, false));
    EXPECT_EQ(b.take(5).sgp41_uncompensated_total, 2u);
    const auto s = b.take(10);
    EXPECT_FALSE(s.voc_raw);
    EXPECT_EQ(s.sgp41_uncompensated_total, 2u);
    EXPECT_EQ(s.sgp41_sht45_fallback_total, 1u);
}

TEST(Snapshot, GasIndexIsLeftOutWhileStartingAndAfterAQuietWindow)
{
    sensors::SnapshotBuilder b;
    b.set_gas_raw(30'112, 15'004, sensors::Sgp41::Compensation::Live);
    b.set_gas_index(0, 0);  // blackout
    auto s = b.take(60);
    EXPECT_FALSE(s.voc_index);
    EXPECT_FALSE(s.nox_index);
    EXPECT_EQ(s.voc_raw, 30'112);  // the raw signals are there from the start
    EXPECT_EQ(s.nox_raw, 15'004);
    b.set_gas_raw(29'874, 15'212, sensors::Sgp41::Compensation::Live);
    b.set_gas_index(104, 1);
    s = b.take(120);
    EXPECT_EQ(s.voc_index, 104);
    EXPECT_EQ(s.nox_index, 1);
    EXPECT_EQ(s.voc_raw, 29'874);
    s = b.take(180);  // no sample in this window
    EXPECT_FALSE(s.voc_index);
    EXPECT_FALSE(s.voc_raw);
}

// --- Payload -------------------------------------------------------------------------------------

TEST(Payload, FixedPointFormatting)
{
    EXPECT_EQ(telemetry::fixed(22'415, 1000, 2), "22.42");
    EXPECT_EQ(telemetry::fixed(22'414, 1000, 2), "22.41");
    EXPECT_EQ(telemetry::fixed(-50, 1000, 2), "-0.05");
    EXPECT_EQ(telemetry::fixed(-4, 1000, 2), "0.00");
    EXPECT_EQ(telemetry::fixed(96'312'000, 100'000, 2), "963.12");
    EXPECT_EQ(telemetry::fixed(5, 1, 0), "5");
}

TEST(Payload, JsonEscaping)
{
    EXPECT_EQ(telemetry::json_escape("a\"b\\c"), "a\\\"b\\\\c");
    EXPECT_EQ(telemetry::json_escape("line\nnext\x01"), "line\\nnext\\u0001");
    EXPECT_EQ(telemetry::json_escape("Küche"), "Küche");
}

TEST(Payload, Rfc3339Offset)
{
    EXPECT_EQ(telemetry::rfc3339_offset("2026-11-20T14:05:00+0100"), "2026-11-20T14:05:00+01:00");
    EXPECT_EQ(telemetry::rfc3339_offset("2026-07-01T08:00:00-0430"), "2026-07-01T08:00:00-04:30");
}

TEST(Payload, DiagJsonNamesEveryReadingAfterItsSensor)
{
    sensors::SensorSnapshot s;
    s.temperature_mc = 22'412;
    s.humidity_mpercent = 45'200;
    s.pressure_milli_pa = 96'312'000;
    s.co2_ppm = 812;
    s.co2_age_s = 140;
    s.voc_index = 104;
    s.nox_index = 1;
    s.voc_raw = 29'874;
    s.nox_raw = 15'212;
    s.scd41_temperature_mc = 23'184;
    s.scd41_humidity_mpercent = 39'615;
    s.bmp58x_temperature_mc = 22'709;
    s.chip_temperature_mc = 31'652;
    s.sht45_samples = 60;
    s.scd41_samples = 12;
    s.bmp58x_samples = 59;
    s.status = {sensors::SensorState::Ok, sensors::SensorState::Unknown, sensors::SensorState::Retrying,
                sensors::SensorState::Failed, std::nullopt, std::nullopt};
    s.sht45_failures_last_60 = 2;
    s.sgp41_uncompensated_total = 4;
    s.sgp41_sht45_fallback_total = 1;
    s.counters = {3, 1, 0, 120, 9, 2};  // the light sensor's 9 is not sent: this board has none
    const std::string json = telemetry::diag_json(
        s, {"climasense-a1b2c3", "Living room", "2026-11-20T14:05:00+01:00", -58, 3600, nullptr, 4, 7});
    EXPECT_EQ(json,
              "{\"id\":\"climasense-a1b2c3\",\"name\":\"Living room\",\"time\":\"2026-11-20T14:05:00+01:00\","
              "\"sht45_temperature_c\":22.412,\"sht45_humidity_pct\":45.200,\"sht45_samples\":60,\"sht45_failures_last_60\":2,"
              "\"scd41_co2_ppm\":812,\"scd41_age_s\":140,\"scd41_temperature_c\":23.184,\"scd41_humidity_pct\":39.615,"
              "\"scd41_samples\":12,"
              "\"sgp41_voc_index\":104,\"sgp41_nox_index\":1,\"sgp41_voc_raw\":29874,\"sgp41_nox_raw\":15212,"
              "\"bmp58x_pressure_hpa\":963.120,\"bmp58x_temperature_c\":22.709,\"bmp58x_samples\":59,"
              "\"chip_temperature_c\":31.652,"
              "\"sht45_state\":\"ok\",\"scd41_state\":\"unknown\",\"sgp41_state\":\"retrying\","
              "\"bmp58x_state\":\"failed\","
              "\"sht45_failures_total\":3,\"scd41_failures_total\":1,\"sgp41_failures_total\":0,"
              "\"sgp41_uncompensated_total\":4,\"sgp41_sht45_fallback_total\":1,"
              "\"bmp58x_failures_total\":120,\"rail_recoveries_total\":2,"
              "\"wifi_disconnects_total\":4,\"mqtt_disconnects_total\":7,"
              "\"rssi_dbm\":-58,\"uptime_s\":3600}");
}

TEST(Payload, StateJsonHasOnlyTheRoomsValues)
{
    sensors::SensorSnapshot s;
    s.temperature_mc = 22'412;
    s.humidity_mpercent = 45'200;
    s.pressure_milli_pa = 96'312'000;
    s.co2_ppm = 812;
    s.co2_age_s = 140;
    s.voc_index = 104;
    s.nox_index = 1;
    s.illuminance_mlx = 312'456;
    s.ir_ratio_milli = 1'234;
    s.sound_leq_mdb = 41'250;
    s.sound_max_mdb = 58'949;
    s.voc_raw = 29'874;
    s.ir_mcounts = 4'567;
    s.chip_temperature_mc = 31'652;
    s.sht45_samples = 60;
    s.status.veml6031 = sensors::SensorState::Ok;
    diagnostics::SystemStats sys;
    sys.heap_free_bytes = 211'456;
    const telemetry::StateMeta meta{"climasense-a1b2c3", "Living room", "2026-11-20T14:05:00+01:00", -58, 3600, &sys, 4, 7};
    const std::string json = telemetry::state_json(s, meta);
    EXPECT_EQ(json,
              "{\"id\":\"climasense-a1b2c3\",\"name\":\"Living room\",\"time\":\"2026-11-20T14:05:00+01:00\","
              "\"temperature_c\":22.412,\"humidity_pct\":45.200,\"pressure_hpa\":963.120,\"co2_ppm\":812,"
              "\"co2_age_s\":140,\"voc_index\":104,\"nox_index\":1,\"illuminance_lx\":312.456,\"ir_ratio\":1.234,"
              "\"sound_leq_dba\":41.3,\"sound_max_dba\":58.9}");
    // kStateFields lists exactly these, in this order.
    std::string keys;
    for (const std::string_view f : telemetry::kStateFields) {
        keys += ",\"" + std::string(f) + "\":";
    }
    std::string found;
    for (std::size_t at = json.find(",\"temperature_c"); at != std::string::npos; at = json.find(",\"", at + 1)) {
        found += json.substr(at, json.find(':', at) - at + 1);
    }
    EXPECT_EQ(found, keys);
    // The diagnostic message has none of these fields: each sensor's own names instead.
    const std::string diag = telemetry::diag_json(s, meta);
    for (const std::string_view f : telemetry::kStateFields) {
        EXPECT_THAT(diag, Not(HasSubstr("\"" + std::string(f) + "\":"))) << f;
    }
}

TEST(Payload, LightAndSoundValues)
{
    sensors::SensorSnapshot s;
    s.illuminance_mlx = 312'456;
    s.ir_ratio_milli = 1'234;
    s.ir_mcounts = 4'567;
    s.veml6031_samples = 3;
    s.sound_leq_mdb = 41'250;
    s.sound_max_mdb = 58'949;
    s.status.veml6031 = sensors::SensorState::Ok;
    s.status.ics43434 = sensors::SensorState::Retrying;
    const std::string json = telemetry::diag_json(s, {"id", "n", "", std::nullopt, 5});
    EXPECT_THAT(json, HasSubstr("\"veml6031_illuminance_lx\":312.456,\"veml6031_ir_ratio\":1.234,"
                                "\"veml6031_ir_counts\":4.57,\"veml6031_samples\":3,"
                                "\"ics43434_leq_dba\":41.3,\"ics43434_max_dba\":58.9,"));
    EXPECT_THAT(json, HasSubstr("\"veml6031_state\":\"ok\""));
    EXPECT_THAT(json, HasSubstr("\"ics43434_state\":\"retrying\""));
}

TEST(Payload, LightAndSoundLeftOutWithoutTheParts)
{
    sensors::SensorSnapshot s;  // a board without them: no values, no states
    const std::string json = telemetry::diag_json(s, {"id", "n", "", std::nullopt, 5});
    for (const char *field : {"veml6031", "ics43434"}) {
        EXPECT_THAT(json, Not(HasSubstr(field))) << field;
    }
    // With the part but no reading: the values are left out, the count and the state are sent.
    s.status.veml6031 = sensors::SensorState::Failed;
    s.status.ics43434 = sensors::SensorState::Off;
    const std::string with = telemetry::diag_json(s, {"id", "n", "", std::nullopt, 5});
    EXPECT_THAT(with, Not(HasSubstr("illuminance_lx")));
    EXPECT_THAT(with, Not(HasSubstr("ics43434_leq_dba")));
    EXPECT_THAT(with, HasSubstr("\"veml6031_samples\":0"));
    EXPECT_THAT(with, HasSubstr("\"veml6031_failures_total\":0"));
    EXPECT_THAT(with, HasSubstr("\"veml6031_state\":\"failed\""));
    EXPECT_THAT(with, HasSubstr("\"ics43434_state\":\"off\""));
}

TEST(Payload, MissingValuesAreLeftOutNotZero)
{
    sensors::SensorSnapshot s;
    s.temperature_mc = 21'000;
    const std::string json = telemetry::diag_json(s, {"id", "Na\"me", "", std::nullopt, 5});
    EXPECT_THAT(json, Not(HasSubstr("co2_ppm")));
    EXPECT_THAT(json, Not(HasSubstr("scd41_age_s")));
    EXPECT_THAT(json, Not(HasSubstr("\"time\"")));  // the key; "uptime_s" contains the word
    EXPECT_THAT(json, Not(HasSubstr("rssi_dbm")));
    EXPECT_THAT(json, Not(HasSubstr("voc_raw")));
    EXPECT_THAT(json, Not(HasSubstr("scd41_temperature_c")));
    EXPECT_THAT(json, Not(HasSubstr("bmp58x_temperature_c")));
    EXPECT_THAT(json, Not(HasSubstr("chip_temperature_c")));
    EXPECT_THAT(json, HasSubstr("\"sht45_samples\":0"));  // counts are always sent: 0 is the news
    EXPECT_THAT(json, HasSubstr("\"scd41_samples\":0"));
    EXPECT_THAT(json, HasSubstr("\"bmp58x_samples\":0"));
    EXPECT_THAT(json, HasSubstr("\"sht45_failures_last_60\":0"));
    // So are the counters, which count since start: 0 says nothing went wrong.
    for (const char *field : {"sht45_failures_total", "scd41_failures_total", "sgp41_failures_total",
                              "sgp41_uncompensated_total", "sgp41_sht45_fallback_total",
                              "bmp58x_failures_total", "rail_recoveries_total", "wifi_disconnects_total",
                              "mqtt_disconnects_total"}) {
        EXPECT_THAT(json, HasSubstr("\"" + std::string(field) + "\":0")) << field;
    }
    EXPECT_THAT(json, HasSubstr("\"sht45_state\":\"unknown\""));  // so are the states: no sensor task
    EXPECT_THAT(json, HasSubstr("\"bmp58x_state\":\"unknown\""));
    EXPECT_THAT(json, HasSubstr("\"name\":\"Na\\\"me\""));
    EXPECT_THAT(json, HasSubstr("\"sht45_temperature_c\":21.000"));
}

TEST(Payload, SystemStatsComeLast)
{
    diagnostics::SystemStats sys;
    sys.heap_free_bytes = 211'456;
    sys.heap_min_free_bytes = 180'012;
    sys.heap_largest_block_bytes = 126'976;
    sys.cpu_load_permille = 34;
    sys.add_task("main", 4'312);
    sys.add_task("Tmr Svc", 1'204);
    sys.add_task("IDLE", 772);
    sensors::SensorSnapshot s;
    const std::string json = telemetry::diag_json(s, {"id", "n", "", std::nullopt, 5, &sys});
    EXPECT_THAT(json, EndsWith("\"uptime_s\":5,\"heap_free_bytes\":211456,\"heap_min_free_bytes\":180012,"
                               "\"heap_largest_block_bytes\":126976,\"cpu_load_pct\":3.4,"
                               "\"stack_min_free_bytes\":772,\"stack_free_main_bytes\":4312,"
                               "\"stack_free_tmr_svc_bytes\":1204,\"stack_free_idle_bytes\":772}"));
}

TEST(Payload, UsbDiagnosticsOmitAbsentPhasesAndInvalidVoltages)
{
    sensors::SensorSnapshot s;
    telemetry::StateMeta meta{"id", "n", "", std::nullopt};
    EXPECT_THAT(telemetry::diag_json(s, meta), Not(HasSubstr("cc_startup")));
    meta.cc.startup = {10, 0, 1, 475, 496};
    meta.cc.wifi.errors = 2;
    const auto json = telemetry::diag_json(s, meta);
    EXPECT_THAT(json, HasSubstr(R"("cc_startup_min_mv":475,"cc_startup_max_mv":496)"));
    EXPECT_THAT(json, HasSubstr(R"("cc_wifi_polls":0,"cc_wifi_errors":2)"));
    EXPECT_THAT(json, Not(HasSubstr("cc_wifi_min_mv")));
    EXPECT_THAT(json, Not(HasSubstr("cc_longest_gap_ms")));
    meta.cc.longest_gap_ms = 71;
    EXPECT_THAT(telemetry::diag_json(s, meta), HasSubstr(R"("cc_longest_gap_ms":71)"));
    EXPECT_THAT(telemetry::state_json(s, meta), Not(HasSubstr("cc_startup")));
}

TEST(Payload, SensorSupplyHeldOffIsReported)
{
    const sensors::SensorSnapshot s;
    telemetry::StateMeta meta{};
    EXPECT_THAT(telemetry::diag_json(s, meta), Not(HasSubstr("sensor_supply_latch")));
    meta.sensor_latch = "gas_silent";
    EXPECT_THAT(telemetry::diag_json(s, meta), HasSubstr(R"("sensor_supply_latch":"gas_silent")"));
    telemetry::BootInfo info;
    EXPECT_THAT(telemetry::boot_json(info), Not(HasSubstr("sensor_supply_latch")));
    EXPECT_THAT(telemetry::boot_json(info), Not(HasSubstr("failed_starts")));
    info.failed_starts = 4;
    EXPECT_THAT(telemetry::boot_json(info), HasSubstr(R"("failed_starts":4)"));
    info.sensor_latch = "gas_silent";
    EXPECT_THAT(telemetry::boot_json(info), HasSubstr(R"("sensor_supply_latch":"gas_silent")"));
}

TEST(Payload, DisplayFaultIsReported)
{
    const sensors::SensorSnapshot s;
    telemetry::StateMeta meta{};
    EXPECT_THAT(telemetry::diag_json(s, meta), Not(HasSubstr("display_fault")));
    meta.display_fault = "display supply not ready";
    EXPECT_THAT(telemetry::diag_json(s, meta), HasSubstr(R"("display_fault":"display supply not ready")"));
}

TEST(Payload, LoadsLeftOutOnAWeakChargerAreReported)
{
    const sensors::SensorSnapshot s;
    telemetry::StateMeta meta{};
    EXPECT_THAT(telemetry::diag_json(s, meta), Not(HasSubstr("loads_left_out")));
    meta.loads_left_out = "radar, display";
    EXPECT_THAT(telemetry::diag_json(s, meta), HasSubstr(R"("loads_left_out":"radar, display")"));
}

TEST(Payload, TheSagOfTheSupplyIsReported)
{
    const sensors::SensorSnapshot s;
    telemetry::StateMeta meta{};
    EXPECT_THAT(telemetry::diag_json(s, meta), Not(HasSubstr("supply_sag")));
    meta.supply_sag_permille = 74;
    EXPECT_THAT(telemetry::diag_json(s, meta), HasSubstr(R"("supply_sag_pct":7.4)"));
}

TEST(Payload, WhetherAPanelIsRememberedIsReported)
{
    const sensors::SensorSnapshot s;
    telemetry::StateMeta meta{};
    EXPECT_THAT(telemetry::diag_json(s, meta), Not(HasSubstr("panel_remembered")));  // no display lines
    meta.panel_remembered = false;
    EXPECT_THAT(telemetry::diag_json(s, meta), HasSubstr(R"("panel_remembered":0)"));
    meta.panel_remembered = true;
    EXPECT_THAT(telemetry::diag_json(s, meta), HasSubstr(R"("panel_remembered":1)"));
    EXPECT_THAT(telemetry::state_json(s, meta), Not(HasSubstr("panel_remembered")));
}

TEST(Payload, InputCurrentAndTheLastCutOff)
{
    const sensors::SensorSnapshot s;
    telemetry::StateMeta meta{};
    EXPECT_THAT(telemetry::diag_json(s, meta), Not(HasSubstr("input_current")));
    meta.input_current = board::InputInterval{95, 212, 730};
    meta.input_current_highest_ma = 640;
    EXPECT_THAT(telemetry::diag_json(s, meta),
                HasSubstr(R"("input_current_min_ma":95,"input_current_avg_ma":212,"input_current_max_ma":730,)"
                          R"("input_current_highest_ma":640)"));
    EXPECT_THAT(telemetry::diag_json(s, meta), Not(HasSubstr("input_current_check")));
    meta.input_current_check = board::to_string(board::InputPath::Open);
    EXPECT_THAT(telemetry::diag_json(s, meta), HasSubstr(R"("input_current_check":"open")"));
    EXPECT_THAT(telemetry::state_json(s, meta), Not(HasSubstr("input_current")));

    telemetry::BootInfo info;
    EXPECT_THAT(telemetry::boot_json(info), Not(HasSubstr("cut_off")));
    info.cut_off = board::cut_off({}, board::CutReason::Limit, 1234, 1100, 1800000000);
    EXPECT_THAT(telemetry::boot_json(info),
                HasSubstr(R"("cut_off":{"reason":"limit","current_ma":1234,"limit_ma":1100,"in_a_row":1,)"
                          R"("time":1800000000,"input_switch":"unknown","loads":"held_off"})"));
    info.cut_off.failed = board::CutOffRecord::kCameBack;
    EXPECT_THAT(telemetry::boot_json(info), HasSubstr(R"("input_switch":"came_back","loads":"held_off"})"));
    info.cut_off.failed = board::CutOffRecord::kStillRunning;
    EXPECT_THAT(telemetry::boot_json(info), HasSubstr(R"("input_switch":"did_not_open")"));
    info.cut_off = board::cut_off({}, board::CutReason::Command, 200, 1100, 0);
    info.cut_off.state = board::CutState::Released;
    info.cut_off.held = 1;
    EXPECT_THAT(telemetry::boot_json(info),
                HasSubstr(R"("in_a_row":0,"input_switch":"stayed_off","loads":"released"})"));
}

TEST(Payload, SystemStatsWithoutLoadOrTasks)
{
    diagnostics::SystemStats sys;  // the first sample after start, or more tasks than the table holds
    sys.heap_free_bytes = 200'000;
    sys.heap_min_free_bytes = 190'000;
    sys.heap_largest_block_bytes = 100'000;
    sensors::SensorSnapshot s;
    const std::string json = telemetry::diag_json(s, {"id", "n", "", std::nullopt, 5, &sys});
    EXPECT_THAT(json, EndsWith("\"uptime_s\":5,\"heap_free_bytes\":200000,\"heap_min_free_bytes\":190000,"
                               "\"heap_largest_block_bytes\":100000}"));
    sys.cpu_load_permille = 1000;
    EXPECT_THAT(telemetry::diag_json(s, {"id", "n", "", std::nullopt, 5, &sys}), EndsWith("\"cpu_load_pct\":100.0}"));
    sys.cpu_load_permille = 0;
    EXPECT_THAT(telemetry::diag_json(s, {"id", "n", "", std::nullopt, 5, &sys}), EndsWith("\"cpu_load_pct\":0.0}"));

    // No record at all: none of its fields.
    const std::string without = telemetry::diag_json(s, {"id", "n", "", std::nullopt, 5});
    for (const char *field : {"heap_", "cpu_load", "stack_"}) {
        EXPECT_THAT(without, Not(HasSubstr(field))) << field;
    }
}

TEST(Payload, Topics)
{
    EXPECT_EQ(telemetry::state_topic("climasense", "climasense-a1b2c3"), "climasense/climasense-a1b2c3/state");
    EXPECT_EQ(telemetry::diag_topic("climasense", "climasense-a1b2c3"), "climasense/climasense-a1b2c3/diag");
    EXPECT_EQ(telemetry::status_topic("home/climate", "x"), "home/climate/x/status");
    EXPECT_EQ(telemetry::ha_status_topic("homeassistant"), "homeassistant/status");
}

// --- Home Assistant discovery --------------------------------------------------------------------

TEST(Discovery, OneRetainedConfigPerValue)
{
    const auto messages = telemetry::discovery_messages(
        {"homeassistant", "climasense", "climasense-a1b2c3", "Living \"room\"", "v1.0", "", false, false});
    ASSERT_EQ(messages.size(), 49u);  // 40 values, 4 sensor states, 5 renamed fields cleared
    EXPECT_EQ(messages[0].topic, "homeassistant/sensor/climasense-a1b2c3/temperature_c/config");

    const std::string &t = messages[0].payload;
    EXPECT_THAT(t, HasSubstr("\"unique_id\":\"climasense-a1b2c3_temperature_c\""));
    EXPECT_THAT(t, HasSubstr("\"state_topic\":\"climasense/climasense-a1b2c3/state\""));
    EXPECT_THAT(t, HasSubstr("\"value_template\":\"{{ value_json.temperature_c }}\""));
    EXPECT_THAT(t, HasSubstr("\"unit_of_measurement\":\"°C\""));
    EXPECT_THAT(t, HasSubstr("\"device_class\":\"temperature\""));
    EXPECT_THAT(t, HasSubstr("\"availability_topic\":\"climasense/climasense-a1b2c3/status\""));
    EXPECT_THAT(t, HasSubstr("\"name\":\"Living \\\"room\\\"\""));  // device name escaped
    EXPECT_THAT(t, Not(HasSubstr("entity_category")));
    EXPECT_THAT(t, Not(HasSubstr("enabled_by_default")));
}

TEST(Discovery, DeviceCarriesTheBoardRevisionAsHardwareVersion)
{
    const auto with = telemetry::discovery_messages({"homeassistant", "climasense", "id", "n", "0.9.0", "2.0", false, false});
    EXPECT_THAT(with[0].payload, HasSubstr("\"hw_version\":\"2.0\",\"sw_version\":\"0.9.0\""));
    const auto without = telemetry::discovery_messages({"homeassistant", "climasense", "id", "n", "0.9.0", "", false, false});
    EXPECT_THAT(without[0].payload, Not(HasSubstr("hw_version")));
}

TEST(Discovery, RoomValuesFromTheStateTopicTheRestFromTheDiagnosticTopic)
{
    const auto messages = telemetry::discovery_messages({"homeassistant", "base", "id", "n", "v", "2.0", true, true});
    std::size_t from_state = 0;
    for (const auto &m : messages) {
        if (m.payload.empty()) {
            continue;  // a renamed field's old entity, cleared
        }
        const std::string field = m.topic.substr(std::string("homeassistant/sensor/id/").size(),
                                                 m.topic.size() - std::string("homeassistant/sensor/id/").size() -
                                                     std::string("/config").size());
        const bool room = std::find(telemetry::kStateFields.begin(), telemetry::kStateFields.end(), field) !=
                          telemetry::kStateFields.end();
        EXPECT_THAT(m.payload, HasSubstr(room ? "\"state_topic\":\"base/id/state\"" : "\"state_topic\":\"base/id/diag\""))
            << field;
        from_state += room ? 1 : 0;
    }
    EXPECT_EQ(from_state, telemetry::kStateFields.size());  // every room value is announced on revision 2.0
}

TEST(Discovery, IndicesHaveNoClassAndDiagnosticsAreMarked)
{
    const auto messages = telemetry::discovery_messages({"homeassistant", "climasense", "id", "n", "v", "", false, false});
    const auto find = [&](std::string_view field) {
        return *std::find_if(messages.begin(), messages.end(),
                             [&](const telemetry::Message &m) { return m.topic.find(field) != std::string::npos; });
    };
    EXPECT_THAT(find("voc_index").payload, Not(HasSubstr("device_class")));
    EXPECT_THAT(find("rssi_dbm").payload, HasSubstr("\"entity_category\":\"diagnostic\""));
    EXPECT_THAT(find("uptime_s").payload, HasSubstr("\"device_class\":\"duration\""));
    EXPECT_THAT(find("co2_age_s").payload, HasSubstr("\"entity_category\":\"diagnostic\""));
    EXPECT_THAT(find("co2_age_s").payload, Not(HasSubstr("enabled_by_default")));
}

TEST(Discovery, BoardDiagnosticsAreSwitchedOff)
{
    const auto messages = telemetry::discovery_messages({"homeassistant", "climasense", "id", "n", "v", "", false, false});
    const auto find = [&](std::string_view field) {
        return *std::find_if(messages.begin(), messages.end(),
                             [&](const telemetry::Message &m) { return m.topic.find(field) != std::string::npos; });
    };
    for (const std::string_view field :
         {"sht45_temperature_c", "sht45_humidity_pct", "sht45_samples", "scd41_co2_ppm", "scd41_age_s",
          "scd41_temperature_c", "scd41_humidity_pct", "scd41_samples", "sgp41_voc_index", "sgp41_nox_index",
          "sgp41_voc_raw", "sgp41_nox_raw", "bmp58x_pressure_hpa", "bmp58x_temperature_c", "bmp58x_samples",
          "chip_temperature_c"}) {
        const std::string &p = find(field).payload;
        EXPECT_THAT(p, HasSubstr("\"entity_category\":\"diagnostic\"")) << field;
        EXPECT_THAT(p, HasSubstr("\"enabled_by_default\":false")) << field;
    }
    EXPECT_THAT(find("scd41_temperature_c").payload, HasSubstr("\"device_class\":\"temperature\""));
    EXPECT_THAT(find("sgp41_voc_raw").payload, Not(HasSubstr("unit_of_measurement")));
    EXPECT_THAT(find("scd41_co2_ppm").payload, HasSubstr("\"device_class\":\"carbon_dioxide\""));
}

TEST(Discovery, SystemStatsAreDiagnosticAndSwitchedOff)
{
    const auto messages = telemetry::discovery_messages({"homeassistant", "climasense", "id", "n", "v", "", false, false});
    const auto find = [&](std::string_view field) {
        return *std::find_if(messages.begin(), messages.end(), [&](const telemetry::Message &m) {
            return m.topic == "homeassistant/sensor/id/" + std::string(field) + "/config";
        });
    };
    for (const std::string_view field :
         {"heap_free_bytes", "heap_min_free_bytes", "heap_largest_block_bytes", "stack_min_free_bytes"}) {
        const std::string &p = find(field).payload;
        EXPECT_THAT(p, HasSubstr("\"unit_of_measurement\":\"B\"")) << field;
        EXPECT_THAT(p, HasSubstr("\"device_class\":\"data_size\"")) << field;
        EXPECT_THAT(p, HasSubstr("\"entity_category\":\"diagnostic\"")) << field;
        EXPECT_THAT(p, HasSubstr("\"enabled_by_default\":false")) << field;
    }
    const std::string &load = find("cpu_load_pct").payload;
    EXPECT_THAT(load, HasSubstr("\"unit_of_measurement\":\"%\""));
    EXPECT_THAT(load, Not(HasSubstr("device_class")));
    EXPECT_THAT(load, HasSubstr("\"enabled_by_default\":false"));
    // The stacks of the single tasks are not announced: their set changes while the board runs.
    for (const auto &m : messages) {
        EXPECT_THAT(m.topic, Not(HasSubstr("stack_free_"))) << m.topic;
    }
}

TEST(Discovery, CountersAreTotalIncreasingDiagnosticAndSwitchedOff)
{
    const auto topic = [](std::string_view field) { return "homeassistant/sensor/id/" + std::string(field) + "/config"; };
    const auto find = [&](const std::vector<telemetry::Message> &messages, std::string_view field) {
        return std::find_if(messages.begin(), messages.end(),
                            [&](const telemetry::Message &m) { return m.topic == topic(field); });
    };
    const auto messages = telemetry::discovery_messages({"homeassistant", "climasense", "id", "n", "v", "", false, false});
    for (const std::string_view field :
         {"sht45_failures_total", "scd41_failures_total", "sgp41_failures_total", "bmp58x_failures_total",
          "sgp41_uncompensated_total", "sgp41_sht45_fallback_total",
          "rail_recoveries_total", "wifi_disconnects_total", "mqtt_disconnects_total"}) {
        const auto m = find(messages, field);
        ASSERT_NE(m, messages.end()) << field;
        EXPECT_THAT(m->payload, HasSubstr("\"state_class\":\"total_increasing\"")) << field;
        EXPECT_THAT(m->payload, Not(HasSubstr("unit_of_measurement"))) << field;
        EXPECT_THAT(m->payload, Not(HasSubstr("device_class"))) << field;
        EXPECT_THAT(m->payload, HasSubstr("\"entity_category\":\"diagnostic\"")) << field;
        EXPECT_THAT(m->payload, HasSubstr("\"enabled_by_default\":false")) << field;
    }
    const auto recent = find(messages, "sht45_failures_last_60");
    ASSERT_NE(recent, messages.end());
    EXPECT_THAT(recent->payload, HasSubstr("\"state_class\":\"measurement\""));
    EXPECT_THAT(recent->payload, HasSubstr("\"enabled_by_default\":false"));
    // Everything else stays a measurement.
    EXPECT_THAT(find(messages, "temperature_c")->payload, HasSubstr("\"state_class\":\"measurement\""));
    EXPECT_THAT(find(messages, "uptime_s")->payload, HasSubstr("\"state_class\":\"measurement\""));
    // The light sensor's counter only on a board with it.
    EXPECT_EQ(find(messages, "veml6031_failures_total"), messages.end());
    const auto with = telemetry::discovery_messages({"homeassistant", "climasense", "id", "n", "v", "2.0", true, true});
    ASSERT_NE(find(with, "veml6031_failures_total"), with.end());
    EXPECT_THAT(find(with, "veml6031_failures_total")->payload, HasSubstr("\"state_class\":\"total_increasing\""));
}

TEST(Discovery, SensorStatesAreEnumSensors)
{
    const auto messages = telemetry::discovery_messages({"homeassistant", "climasense", "id", "n", "v", "", false, false});
    const auto &m = messages[40];  // after the 40 values
    EXPECT_EQ(m.topic, "homeassistant/sensor/id/sht45_state/config");
    EXPECT_THAT(m.payload, HasSubstr("\"name\":\"SHT45\""));
    EXPECT_THAT(m.payload, HasSubstr("\"unique_id\":\"id_sht45_state\""));
    EXPECT_THAT(m.payload, HasSubstr("\"value_template\":\"{{ value_json.sht45_state }}\""));
    EXPECT_THAT(m.payload,
                HasSubstr("\"device_class\":\"enum\",\"options\":[\"unknown\",\"ok\",\"retrying\",\"failed\",\"off\"]"));
    EXPECT_THAT(m.payload, HasSubstr("\"entity_category\":\"diagnostic\""));
    EXPECT_THAT(m.payload, Not(HasSubstr("enabled_by_default")));  // on: they are the reason to look
    EXPECT_THAT(m.payload, Not(HasSubstr("state_class")));          // not allowed for an enum sensor
    EXPECT_EQ(messages[43].topic, "homeassistant/sensor/id/bmp58x_state/config");
}

TEST(Discovery, RenamedFieldsOldEntitiesAreRemoved)
{
    const auto messages = telemetry::discovery_messages({"homeassistant", "climasense", "id", "n", "v", "", false, false});
    ASSERT_GE(messages.size(), 5u);
    const auto *last = &messages[messages.size() - 5];
    EXPECT_EQ(last[0].topic, "homeassistant/sensor/id/bmp580_temperature_c/config");
    EXPECT_EQ(last[1].topic, "homeassistant/sensor/id/bmp580_samples/config");
    EXPECT_EQ(last[2].topic, "homeassistant/sensor/id/bmp580_state/config");
    EXPECT_EQ(last[3].topic, "homeassistant/sensor/id/voc_raw/config");
    EXPECT_EQ(last[4].topic, "homeassistant/sensor/id/nox_raw/config");
    for (int i = 0; i < 5; ++i) {
        EXPECT_TRUE(last[i].payload.empty()) << last[i].topic;  // empty and retained: the entity goes
    }
}

TEST(Discovery, LightSensorAndMicrophoneOnlyOnABoardWithThem)
{
    const auto topics = [](const std::vector<telemetry::Message> &messages) {
        std::string all;
        for (const auto &m : messages) {
            all += m.topic + "\n";
        }
        return all;
    };
    const auto none = telemetry::discovery_messages({"homeassistant", "climasense", "id", "n", "v", "1.0", false, false});
    for (const char *field : {"illuminance_lx", "ir_ratio", "sound_leq_dba", "sound_max_dba", "veml6031", "ics43434"}) {
        EXPECT_THAT(topics(none), Not(HasSubstr(field))) << field;
    }

    const auto both = telemetry::discovery_messages({"homeassistant", "climasense", "id", "n", "v", "2.0", true, true});
    ASSERT_EQ(both.size(), 62u);  // 51 values, 6 sensor states, 5 renamed fields cleared
    const auto find = [&](std::string_view field) {
        return *std::find_if(both.begin(), both.end(), [&](const telemetry::Message &m) {
            return m.topic == "homeassistant/sensor/id/" + std::string(field) + "/config";
        });
    };
    const std::string &lux = find("illuminance_lx").payload;
    EXPECT_THAT(lux, HasSubstr("\"device_class\":\"illuminance\""));
    EXPECT_THAT(lux, HasSubstr("\"unit_of_measurement\":\"lx\""));
    EXPECT_THAT(lux, Not(HasSubstr("entity_category")));
    for (const char *field : {"sound_leq_dba", "sound_max_dba"}) {
        const std::string &p = find(field).payload;
        EXPECT_THAT(p, HasSubstr("\"device_class\":\"sound_pressure\"")) << field;
        EXPECT_THAT(p, HasSubstr("\"unit_of_measurement\":\"dBA\"")) << field;
    }
    EXPECT_THAT(find("ir_ratio").payload, Not(HasSubstr("device_class")));
    EXPECT_THAT(find("ir_ratio").payload, Not(HasSubstr("unit_of_measurement")));
    EXPECT_THAT(find("veml6031_ir_counts").payload, Not(HasSubstr("device_class")));
    EXPECT_THAT(find("veml6031_ir_counts").payload, HasSubstr("\"enabled_by_default\":false"));
    EXPECT_THAT(find("veml6031_samples").payload, HasSubstr("\"enabled_by_default\":false"));
    EXPECT_THAT(find("veml6031_state").payload, HasSubstr("\"name\":\"VEML6031X00\""));
    EXPECT_THAT(find("ics43434_state").payload, HasSubstr("\"device_class\":\"enum\""));

    const auto light_only = telemetry::discovery_messages({"homeassistant", "climasense", "id", "n", "v", "", true, false});
    EXPECT_THAT(topics(light_only), HasSubstr("/illuminance_lx/"));
    EXPECT_THAT(topics(light_only), Not(HasSubstr("/sound_leq_dba/")));
}

// --- Radar ---------------------------------------------------------------------------------------

TEST(Radar, PresenceMessage)
{
    EXPECT_EQ(telemetry::presence_topic("climasense", "id"), "climasense/id/presence");
    radar::Reading r;
    r.module = radar::Module::Ld2412;
    r.state = radar::State::Ok;
    r.report = {radar::Module::Ld2412, true, true, false, uint8_t{60}, uint8_t{0}, uint16_t{123}};
    EXPECT_EQ(telemetry::presence_json(r, "id", "2026-12-25T10:00:00+01:00"),
              R"({"id":"id","time":"2026-12-25T10:00:00+01:00","state":"ok","presence":1,"moving":1,"still":0,"distance_cm":123})");
    // Without a current report there is no presence, rather than "nobody".
    radar::Reading silent;
    silent.module = radar::Module::Ld2410s;
    silent.state = radar::State::Silent;
    EXPECT_EQ(telemetry::presence_json(silent, "id", ""), R"({"id":"id","state":"silent"})");
}

TEST(Radar, DiagnosticFieldsOnlyWithTheReader)
{
    sensors::SensorSnapshot snapshot;
    telemetry::StateMeta meta{};
    EXPECT_THAT(telemetry::diag_json(snapshot, meta), Not(HasSubstr("radar_")));
    radar::Reading r;
    meta.radar_reading = &r;
    EXPECT_THAT(telemetry::diag_json(snapshot, meta),
                HasSubstr(R"("radar_module":"none","radar_state":"searching","radar_reports_total":0)"));
    r.module = radar::Module::Ld2412;
    r.state = radar::State::Ok;
    r.report = {radar::Module::Ld2412, true, false, true, uint8_t{0}, uint8_t{59}, uint16_t{81}};
    r.reports = 12;
    r.bluetooth_off = true;
    EXPECT_THAT(telemetry::diag_json(snapshot, meta),
                HasSubstr(R"("radar_module":"ld2412","radar_state":"ok","radar_presence":1,"radar_moving":0,"radar_still":1,)"
                          R"("radar_distance_cm":81,"radar_moving_energy":0,"radar_still_energy":59,)"
                          R"("radar_reports_total":12,"radar_bluetooth_off":1)"));
}

TEST(Radar, DiscoveryOnlyOnABoardWithTheConnector)
{
    const auto presence = [](bool connector, bool expected) -> std::optional<std::string> {
        const auto messages = telemetry::discovery_messages(
            {"homeassistant", "climasense", "id", "n", "v", "2.0", true, true, connector, expected});
        for (const auto &m : messages) {
            if (m.topic == "homeassistant/binary_sensor/id/presence/config") {
                return m.payload;
            }
        }
        return std::nullopt;
    };
    EXPECT_FALSE(presence(false, false));
    EXPECT_EQ(presence(true, false), "");  // "Radar installed" is off: the entity goes
    const auto announced = presence(true, true);
    ASSERT_TRUE(announced);
    EXPECT_THAT(*announced, HasSubstr("\"device_class\":\"occupancy\""));
    EXPECT_THAT(*announced, HasSubstr("\"state_topic\":\"climasense/id/presence\""));
    EXPECT_THAT(*announced, HasSubstr("{% else %}None{% endif %}"));
}

TEST(Discovery, SupplyFaultsAreProblemsSwitchedOnByDefault)
{
    const auto find = [](bool supply_faults, const std::string &object) -> std::optional<std::string> {
        const auto messages = telemetry::discovery_messages(
            {"homeassistant", "base", "id", "n", "v", "2.0", true, true, false, false, supply_faults});
        for (const auto &m : messages) {
            if (m.topic == "homeassistant/binary_sensor/id/" + object + "/config") {
                return m.payload;
            }
        }
        return std::nullopt;
    };
    using Names = std::pair<std::string, std::string>;
    for (const auto &[object, field] : {Names{"display_problem", "display_fault"},
                                        Names{"sensor_supply_problem", "sensor_supply_latch"},
                                        Names{"weak_supply_problem", "loads_left_out"}}) {
        EXPECT_FALSE(find(false, object)) << object;  // revision 1.0
        const auto p = find(true, object);
        ASSERT_TRUE(p) << object;
        EXPECT_THAT(*p, HasSubstr("\"unique_id\":\"id_" + object + "\""));
        EXPECT_THAT(*p, HasSubstr("\"state_topic\":\"base/id/diag\""));
        EXPECT_THAT(*p, HasSubstr("\"device_class\":\"problem\""));
        // diag leaves the field out while all is well.
        EXPECT_THAT(*p, HasSubstr("{{ 'ON' if value_json." + field + " is defined else 'OFF' }}"));
        EXPECT_THAT(*p, HasSubstr("{{ {'reason': value_json." + field + " | default('')} | tojson }}"));
        EXPECT_THAT(*p, Not(HasSubstr("enabled_by_default")));
    }
}

// --- Portal: MQTT fields -------------------------------------------------------------------------

TEST(PortalMqtt, BrokerFieldsAreApplied)
{
    const auto r = portal::apply_form("mqtt_form=1&mqtt_host=10.0.0.5&mqtt_port=1884&mqtt_user=s&mqtt_pass=pw"
                                      "&mqtt_topic=home%2Fclimate&ha=1&ha_prefix=hass",
                                      net_ok(), {}, MqttSettings{});
    ASSERT_TRUE(r.ok()) << r.errors[0].message;
    EXPECT_EQ(r.mqtt.host.view(), "10.0.0.5");
    EXPECT_EQ(r.mqtt.port, 1884);
    EXPECT_EQ(r.mqtt.password.view(), "pw");
    EXPECT_EQ(r.mqtt.base_topic.view(), "home/climate");
    EXPECT_TRUE(r.mqtt.ha_discovery);
    EXPECT_EQ(r.mqtt.ha_prefix.view(), "hass");
}

TEST(PortalMqtt, EmptyPasswordKeepsItNoPasswordClearsIt)
{
    auto r = portal::apply_form("mqtt_form=1&mqtt_host=mosquitto.local&mqtt_user=sensor&mqtt_pass=",
                                net_ok(), {}, broker());
    ASSERT_TRUE(r.ok());
    EXPECT_EQ(r.mqtt.password.view(), "mqtt-secret");

    // "No user name or password": both go, also when the user name was still in the form (no script).
    r = portal::apply_form("mqtt_form=1&mqtt_user=sensor&mqtt_pass=&mqtt_nopass=1", net_ok(), {}, broker());
    ASSERT_TRUE(r.ok());
    EXPECT_TRUE(r.mqtt.password.empty());
    EXPECT_TRUE(r.mqtt.username.empty());

    // The script disables both fields, so only the checkbox is sent.
    r = portal::apply_form("mqtt_form=1&mqtt_host=mosquitto.local&mqtt_nopass=1", net_ok(), {}, broker());
    ASSERT_TRUE(r.ok());
    EXPECT_TRUE(r.mqtt.username.empty());
    EXPECT_TRUE(r.mqtt.password.empty());

    r = portal::apply_form("mqtt_form=1&mqtt_pass=x&mqtt_nopass=1", net_ok(), {}, broker());
    EXPECT_TRUE(has_error(r, portal::field::kMqttPassword));
}

TEST(PortalMqtt, ClearingTheUserClearsThePassword)
{
    const auto r = portal::apply_form("mqtt_form=1&mqtt_user=&mqtt_pass=", net_ok(), {}, broker());
    ASSERT_TRUE(r.ok());
    EXPECT_TRUE(r.mqtt.username.empty());
    EXPECT_TRUE(r.mqtt.password.empty());
}

TEST(PortalMqtt, UntickedCheckboxTurnsDiscoveryOffOnlyWithTheMarker)
{
    MqttSettings on = broker();
    on.ha_discovery = true;
    EXPECT_FALSE(portal::apply_form("mqtt_form=1", net_ok(), {}, on).mqtt.ha_discovery);
    EXPECT_TRUE(portal::apply_form("", net_ok(), {}, on).mqtt.ha_discovery);  // no MQTT section sent
}

TEST(PortalMqtt, StateMessageCheckboxWorksLikeDiscovery)
{
    MqttSettings on = broker();
    on.state_message = true;
    EXPECT_FALSE(portal::apply_form("mqtt_form=1", net_ok(), {}, on).mqtt.state_message);
    EXPECT_TRUE(portal::apply_form("mqtt_form=1&state_msg=1", net_ok(), {}, on).mqtt.state_message);
    MqttSettings off = broker();
    off.state_message = false;
    EXPECT_FALSE(portal::apply_form("", net_ok(), {}, off).mqtt.state_message);  // no MQTT section sent
    EXPECT_TRUE(portal::apply_form("", net_ok(), {}, on).mqtt.state_message);
}

TEST(PortalMqtt, BadPortHostAndTopicAreReported)
{
    EXPECT_TRUE(has_error(portal::apply_form("mqtt_port=0", net_ok(), {}, broker()), portal::field::kMqttPort));
    EXPECT_TRUE(has_error(portal::apply_form("mqtt_port=abc", net_ok(), {}, broker()), portal::field::kMqttPort));
    EXPECT_TRUE(has_error(portal::apply_form("mqtt_host=a%20b", net_ok(), {}, broker()), portal::field::kMqttHost));
    EXPECT_TRUE(has_error(portal::apply_form("mqtt_topic=a%2F%23", net_ok(), {}, broker()), portal::field::kMqttTopic));
}

TEST(PortalMqtt, IntervalIsApplied)
{
    auto r = portal::apply_form("mqtt_form=1&mqtt_interval=60", net_ok(), {}, broker());
    ASSERT_TRUE(r.ok()) << r.errors[0].message;
    EXPECT_EQ(r.mqtt.publish_interval_s, 60);
    for (const char *edge : {"mqtt_interval=5", "mqtt_interval=3600"}) {
        EXPECT_TRUE(portal::apply_form(edge, net_ok(), {}, broker()).ok()) << edge;
    }
    // Not in the form: the current interval stays.
    MqttSettings slow = broker();
    slow.publish_interval_s = 120;
    r = portal::apply_form("mqtt_form=1", net_ok(), {}, slow);
    ASSERT_TRUE(r.ok());
    EXPECT_EQ(r.mqtt.publish_interval_s, 120);
}

TEST(PortalMqtt, BadIntervalIsReported)
{
    for (const char *bad : {"mqtt_interval=", "mqtt_interval=0", "mqtt_interval=4", "mqtt_interval=3601",
                            "mqtt_interval=abc", "mqtt_interval=-5", "mqtt_interval=1%20", "mqtt_interval=%zz"}) {
        const auto r = portal::apply_form(bad, net_ok(), {}, broker());
        EXPECT_TRUE(has_error(r, portal::field::kMqttInterval)) << bad;
        EXPECT_EQ(r.mqtt.publish_interval_s, 15) << bad;
    }
}

TEST(PortalPage, FooterNamesTheBoardRevision)
{
    const MqttSettings m = broker();
    const net::NetSettings net;
    const settings::DeviceSettings device;
    portal::PageModel model;
    model.device_id = "climasense-a1b2c3";
    model.firmware_version = "0.9.0";
    model.build_id = "0123";
    model.net = &net;
    model.device = &device;
    model.mqtt = &m;
    EXPECT_THAT(portal::render_settings_page(model), Not(HasSubstr("board revision")));
    model.board_revision = "2.0";
    EXPECT_THAT(portal::render_settings_page(model), HasSubstr("Firmware 0.9.0, build 0123, board revision 2.0."));
    model.setup_only = true;
    model.cc.wifi = {12, 0, 0, 472, 488};
    model.previous_cc_withdrawal = "wifi <unknown>";
    const auto page = portal::render_settings_page(model);
    EXPECT_THAT(page, HasSubstr("USB sensing since Wi-Fi start 472-488 mV"));
    EXPECT_THAT(page, HasSubstr("wifi &lt;unknown&gt;"));
    EXPECT_THAT(page, Not(HasSubstr("USB sensing before Wi-Fi")));
}

TEST(PortalMqtt, PageShowsBrokerButNeverItsPassword)
{
    const MqttSettings m = broker();
    const net::NetSettings net;
    const settings::DeviceSettings device;
    portal::PageModel model;
    model.device_id = "climasense-a1b2c3";
    model.net = &net;
    model.device = &device;
    model.mqtt = &m;
    model.mqtt_password_stored = true;
    const std::string page = portal::render_settings_page(model);
    EXPECT_THAT(page, HasSubstr("value=\"mosquitto.local\""));
    EXPECT_THAT(page, HasSubstr("value=\"1883\""));
    EXPECT_THAT(page, HasSubstr("id=\"mqtt_interval\" value=\"15\""));
    EXPECT_THAT(page, HasSubstr("name=\"mqtt_form\""));
    EXPECT_THAT(page, Not(HasSubstr("mqtt-secret")));
    EXPECT_THAT(page, HasSubstr("id=\"mqtt_nopass\" name=\"mqtt_nopass\" value=\"1\">"));  // a login is stored
}

TEST(PortalMqtt, NoLoginToggleIsTickedWhenNoLoginIsStored)
{
    MqttSettings m = broker();
    m.username.set("");
    m.password.set("");
    const net::NetSettings net;
    const settings::DeviceSettings device;
    portal::PageModel model;
    model.net = &net;
    model.device = &device;
    model.mqtt = &m;
    const std::string page = portal::render_settings_page(model);
    EXPECT_THAT(page, HasSubstr("id=\"mqtt_nopass\" name=\"mqtt_nopass\" value=\"1\" checked>"));

    m.username.set("sensor");  // a user name without a password: not "no login"
    EXPECT_THAT(portal::render_settings_page(model), HasSubstr("id=\"mqtt_nopass\" name=\"mqtt_nopass\" value=\"1\">"));
}

TEST(Topics, Configuration)
{
    EXPECT_EQ(telemetry::config_topic("climasense", "climasense-abc123"), "climasense/climasense-abc123/config");
    EXPECT_EQ(telemetry::config_set_topic("climasense", "climasense-abc123"),
              "climasense/climasense-abc123/set/config");
    EXPECT_EQ(telemetry::config_result_topic("climasense", "climasense-abc123"),
              "climasense/climasense-abc123/config/result");
}

TEST(Topics, RailCommand)
{
    EXPECT_EQ(telemetry::rails_set_topic("climasense", "climasense-abc123"), "climasense/climasense-abc123/set/rails");
    EXPECT_EQ(telemetry::rails_topic("climasense", "climasense-abc123"), "climasense/climasense-abc123/rails");
    EXPECT_EQ(telemetry::led_set_topic("climasense", "climasense-abc123"), "climasense/climasense-abc123/set/led");
    EXPECT_EQ(telemetry::led_topic("climasense", "climasense-abc123"), "climasense/climasense-abc123/led");
}

TEST(Snapshot, Co2AgeLimitCanBeSet)
{
    sensors::SnapshotBuilder b;
    b.set_co2_max_age(180);
    b.add_co2(600, 24'000, 40'000, 100);
    EXPECT_TRUE(b.take(280).co2_ppm);
    EXPECT_FALSE(b.take(281).co2_ppm);
}

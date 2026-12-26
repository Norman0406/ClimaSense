// ClimaSense firmware entry point.
// Report the previous run (its last log lines, a crash dump), find out which board this is (the
// board ID, board/revision.h; on a board this firmware does not know, the sensors and the Bluetooth
// scan stay off and only LED, button, Wi-Fi, setup portal, MQTT and updates run), bring up the
// rails, LED and button,
// start the sensor task (sensors/sensor_task.h), Wi-Fi with network time (net/wifi.h) and, when
// needed, the setup portal (portal/portal.h), and publish the sensor values over MQTT at the
// interval set in the portal (15 s by default), with a boot report and WARNING-and-above log
// lines (telemetry/client.h). If switched on, a Bluetooth scan listens for Find Hub tags and
// publishes what it hears (ble/scanner.h). At start the LED shows red, green, blue and white in
// turn (a check of the LED and its colour balance), then the device's status
// (board/status_pattern.h). A long press opens the setup portal; a short press closes it, or
// otherwise shows the status for a few seconds (green: all well). On a board with the e-paper
// display (revision 2.0) the values, the setup portal's network and a running update are shown
// there too (display/display.h). The app task is watched by the
// task watchdog, and the device restarts after an hour offline (net/offline_guard.h).

#include <algorithm>
#include <atomic>
#include <cinttypes>
#include <cstddef>
#include <ctime>
#include <initializer_list>
#include <limits>
#include <optional>
#include <string>

#include "esp_app_desc.h"
#include "esp_chip_info.h"
#include "esp_err.h"
#include "esp_flash.h"
#include "esp_log.h"
#include "esp_system.h"
#include "esp_task_wdt.h"
#include "esp_timer.h"
#include "nvs_flash.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"

#include "board/board.h"
#include "board/button.h"
#include "board/led.h"
#include "board/start_guard.h"
#include "board/status_pattern.h"
#include "ble/scanner.h"
#include "diagnostics/diagnostics.h"
#include "display/display.h"
#include "display/refresh_policy.h"
#include "net/offline_guard.h"
#include "net/wifi.h"
#include "ota/ota.h"
#include "portal/portal.h"
#include "radar/radar.h"
#include "telemetry/client.h"
#include "telemetry/payload.h"
#include "telemetry/rate_limit.h"
#include "settings/led_command.h"
#include "settings/nvs_store.h"
#include "settings/rail_command.h"
#include "settings/remote_config.h"
#include "settings/store.h"
#include "sensors/sensor_task.h"

namespace {

constexpr const char *kTag = "climasense";
// Says in the image which boards it is built for. The section puts it right behind the app description,
// where the firmware on a board looks before it installs an update (ota/logic.h, image_fit).
[[gnu::section(".rodata_custom_desc"), gnu::used]] constexpr ota::BoardMarker kBoardMarker =
    ota::board_marker(board::kSupportedBoards);
constexpr int64_t kHeartbeatPeriodUs = 5'000'000;
constexpr uint8_t kBrightness = 128;
constexpr int64_t kLogCheckPeriodUs = 1'000'000;
// How long a short press shows the status (green when all is well).
constexpr int64_t kShowStatusUs = 5'000'000;
// How often the LED looks for the broker's ack while a message is on its way.
constexpr uint32_t kSendPollMs = 20;
// A tag that was not in range before is reported this long after it was first heard, not at the
// next full interval, so an arrival is known within seconds; the wait lets tags that arrive
// together (wallet and keys) go out in one message.
constexpr int64_t kNewTagDelayUs = 2'000'000;

void log_banner()
{
    const esp_app_desc_t *app = esp_app_get_description();
    esp_chip_info_t chip{};
    esp_chip_info(&chip);
    uint32_t flash_size = 0;
    esp_flash_get_size(nullptr, &flash_size);

    ESP_LOGI(kTag, "ClimaSense firmware %s (ESP-IDF %s, built %s %s)",
             app->version, app->idf_ver, app->date, app->time);
    ESP_LOGI(kTag, "chip revision v%d.%d, %d core(s), flash %" PRIu32 " MB",
             chip.revision / 100, chip.revision % 100, chip.cores, flash_size / (1024 * 1024));
    ESP_LOGI(kTag, "build %s, reset reason: %s", diagnostics::build_id(),
             diagnostics::reset_reason_name(esp_reset_reason()));
}

// Logs where a settings record came from.
template <typename Settings>
void log_loaded(const char *what, const settings::Loaded<Settings> &loaded)
{
    if (loaded.store_failed) {
        ESP_LOGE(kTag, "%s settings: storage unreadable, using build defaults", what);
    } else if (loaded.rejected) {
        ESP_LOGW(kTag, "%s settings: stored values invalid, using build defaults", what);
    } else if (loaded.stored_fields > 0) {
        ESP_LOGI(kTag, "%s settings: %u field(s) from storage, the rest build defaults", what,
                 static_cast<unsigned>(loaded.stored_fields));
    } else {
        ESP_LOGI(kTag, "%s settings: build defaults", what);
    }
}

// Current local time as RFC 3339, or empty while the clock is not set yet.
std::string local_time()
{
    if (!net::time_synced()) {
        return {};
    }
    const time_t now = time(nullptr);
    struct tm local {};
    localtime_r(&now, &local);
    char text[32];
    strftime(text, sizeof(text), "%Y-%m-%dT%H:%M:%S%z", &local);
    return telemetry::rfc3339_offset(text);
}

// A display panel has worked on this unit (settings::load_panel_remembered). Written by the app task,
// read by the portal's too.
std::atomic<bool> g_panel_remembered{false};

bool has_display_lines() { return board::pins().epd_cs != board::kNoPin; }

diagnostics::SystemStats g_system_stats;  // about 0.7 KB: not on the app task's stack

// Publishes the interval's sensor snapshot: the room's values on the state topic, unless switched
// off (MqttSettings::state_message), and on the diagnostic topic the same values with the heap, the
// tasks' stacks and the CPU load since the last message, and the connections lost since start. True
// if the diagnostic message was queued.
bool publish(const sensors::SensorSnapshot &snapshot, const std::string &display_name, bool state_message)
{
    if (!telemetry::connected()) {
        return false;
    }
    const std::string time = local_time();
    diagnostics::sample_system(g_system_stats);
    const auto radar_reading = radar::reading();
    const std::string left_out = board::loads_left_out();
    const telemetry::StateMeta meta{net::device_id(),
                                    display_name,
                                    time,
                                    net::rssi(),
                                    static_cast<uint32_t>(esp_timer_get_time() / 1'000'000),
                                    &g_system_stats,
                                    net::connection_losses(),
                                    telemetry::connection_losses(),
                                    board::cc_diagnostics(),
                                    board::to_string(board::sensor_latch()),
                                    board::take_input_current(),
                                    board::highest_input_current_ma(),
                                    board::revision() == board::Revision::R2_0
                                        ? board::to_string(board::input_path())
                                        : std::string_view{},
                                    display::fault(),
                                    left_out,
                                    board::supply_sag_permille(),
                                    has_display_lines() ? std::optional<bool>(g_panel_remembered) : std::nullopt,
                                    radar_reading ? &*radar_reading : nullptr};
    if (state_message) {
        const std::string json = telemetry::state_json(snapshot, meta);
        if (telemetry::publish_state(json)) {
            ESP_LOGD(kTag, "published: %s", json.c_str());
        }
    }
    const std::string json = telemetry::diag_json(snapshot, meta);
    if (!telemetry::publish_diag(json)) {
        return false;
    }
    ESP_LOGD(kTag, "published: %s", json.c_str());
    return true;
}

// The radar's presence, on a board that may have a radar module (`expected`): with `always` once per
// interval, otherwise only if it has changed since the last message. Also without a module, without a
// presence then: Home Assistant would otherwise show the last one from before the restart.
void publish_presence(bool expected, bool always)
{
    static std::optional<radar::Reading> sent;
    if (!expected) {
        return;
    }
    auto now = radar::reading();
    if (!now) {
        now.emplace().state = radar::State::NoSupply;  // the reader stays off with the loads
    }
    const bool changed = !sent || sent->state != now->state || sent->report.presence != now->report.presence;
    if ((always || changed) && telemetry::publish_presence(telemetry::presence_json(*now, net::device_id(), local_time()))) {
        sent = now;
    }
}

// Publishes the Bluetooth tags heard since the last message, which starts the next window. An
// empty list is sent too: it says this board listened and heard none. Nothing is sent while the
// scan is paused, so that a board that is not listening does not look like one that heard no tag.
ble::Report g_tag_report;  // about 1 KB: not on the app task's stack

void publish_tags()
{
    const auto now_s = static_cast<uint32_t>(esp_timer_get_time() / 1'000'000);
    ble::take_report(now_s, g_tag_report);
    if (!ble::scanning() || !telemetry::connected()) {
        return;
    }
    const std::string time = local_time();
    const std::string json = telemetry::ble_json(g_tag_report, {net::device_id(), time, now_s});
    if (telemetry::publish_ble(json)) {
        ESP_LOGD(kTag, "published: %s", json.c_str());
    }
}

// The boot report: what the last run left behind (reset reason, its last log lines, a crash).
std::string boot_report(const std::string &display_name)
{
    telemetry::BootInfo info;
    info.device_id = net::device_id();
    info.name = display_name;
    info.firmware_version = esp_app_get_description()->version;
    info.board_revision = board::to_string(board::revision());
    info.build_id = diagnostics::build_id();
    info.reset_reason = diagnostics::reset_reason_name(esp_reset_reason());
    if (board::pins().cc_sense != board::kNoPin) {
        info.usb_source = board::to_string(board::source_current());
        // A charger found by its data lines and one ticked in the portal have the same mode.
        info.power_mode = board::charger_found() ? "usb_a_found" : board::to_string(board::active_power());
        info.previous_cc_withdrawal = board::previous_cc_withdrawal();
        info.failed_starts = board::failed_starts();
        info.sensor_latch = board::to_string(board::sensor_latch());
        info.cut_off = board::last_cut_off();
    }
    info.previous_log = diagnostics::previous_log();
    info.on_trial = ota::on_trial();
    const auto crash = diagnostics::crash_summary();
    if (crash) {
        info.crash = telemetry::CrashInfo{crash->reason, crash->task,  crash->pc,         crash->mcause,
                                          crash->mtval,  crash->ra,    crash->sp,         crash->build,
                                          crash->this_build, crash->from_this_reset};
    }
    return telemetry::boot_json(info);
}

// Log lines over MQTT: up to 30 at once, then 10 a minute (one every 6 s). What does not go out is
// counted, by cause, and reported in one note.
telemetry::RateLimiter g_log_limit(30, 6);
uint32_t g_log_rate_limited = 0;
uint32_t g_log_queue_full = 0;

void forward_log_lines()
{
    if (!telemetry::connected()) {
        return;  // the queue keeps up to 16 lines for when the connection is back
    }
    const auto now_s = static_cast<uint32_t>(esp_timer_get_time() / 1'000'000);
    while (const auto line = diagnostics::next_forwarded_line()) {
        if (g_log_limit.allow(now_s)) {
            telemetry::publish_log(telemetry::log_json(*line));
        } else {
            ++g_log_rate_limited;
        }
    }
    g_log_queue_full += diagnostics::take_dropped_forward_lines();
    if ((g_log_rate_limited > 0 || g_log_queue_full > 0) && g_log_limit.allow(now_s)) {
        telemetry::publish_log(telemetry::dropped_log_json(g_log_rate_limited, g_log_queue_full));
        g_log_rate_limited = 0;
        g_log_queue_full = 0;
    }
}

// The loads of this unit that board/load_plan.h may leave out.
board::LoadMask loads_in_use(const settings::DeviceSettings &device, const sensors::SensorSettings &sensor_settings,
                             bool radar_switch)
{
    board::LoadMask loads = sensors::co2_loads(sensor_settings);
    if (radar_switch && device.radar_installed) {
        loads |= board::load::kRadar;
    }
    if (device.tag_scan) {
        loads |= board::load::kScan;
    }
    if (has_display_lines()) {
        loads |= board::load::kDisplay;
    }
    return loads;
}

// What the display shows (display/screen.h): an update and the setup portal take the whole screen;
// otherwise the values, with the most important trouble in a line at the bottom, picked as the
// status LED picks it but whatever the LED's setting. Before the first values (one publish interval
// after the start), the start screen.
display::Screen display_screen(const board::StatusInputs &status, const std::string &display_name,
                               const display::Values *values)
{
    const board::Status picked = board::pick_status(status);
    if (picked == board::Status::Updating) {
        return display::update_screen();
    }
    if (picked == board::Status::Setup) {
        return display::setup_screen(portal::access_point_name());
    }
    if (values == nullptr) {
        return display::start_screen(display_name, esp_app_get_description()->version);
    }
    display::Notice notice = display::Notice::None;
    if (picked == board::Status::NoWifi) {
        notice = display::Notice::NoWifi;
    } else if (picked == board::Status::NoBroker) {
        notice = display::Notice::NoBroker;
    } else if (picked == board::Status::SensorFault) {
        notice = display::Notice::SensorFault;
    } else if (picked == board::Status::WeakSupply) {
        return display::values_screen(display_name, *values, display::Notice::WeakCharger,
                                      board::weak_charger_text(board::loads_off()));
    } else if (board::revision() == board::Revision::R2_0 && board::input_path() != board::InputPath::Ok) {
        // Without the test's result the cut-off may still work.
        return display::values_screen(display_name, *values, display::Notice::NoCutOff,
                                      board::faulty(board::input_path()) ? "" : "Safety cut-off untested");
    }
    return display::values_screen(display_name, *values, notice);
}

void led_self_test()
{
    for (const board::Rgb rgb : {board::colour::kRed, board::colour::kGreen, board::colour::kBlue, board::colour::kWhite}) {
        board::led::set(rgb, kBrightness);
        vTaskDelay(pdMS_TO_TICKS(400));
    }
    board::led::off();
}

// The status LED (board/status_pattern.h): plays the pattern of the current status, from its
// start whenever the status changes. Only the app task drives the LED.
class StatusLed {
public:
    // Updates the LED; returns when it next needs a look (esp_timer time, us). While `sending`,
    // green for a message on its way to the broker covers the pattern.
    int64_t update(board::Status status, bool show_ok, bool sending, int64_t now)
    {
        if (status != status_ || show_ok != show_ok_) {
            if (status != status_) {
                ESP_LOGI(kTag, "status: %s", board::to_string(status));
            }
            status_ = status;
            show_ok_ = show_ok;
            since_ = now;
        }
        const auto elapsed_ms = static_cast<uint32_t>((now - since_) / 1000);
        board::LedStep step = board::status_led(status_, elapsed_ms, show_ok_);
        if (sending) {
            step = {board::colour::kGreen, kSendPollMs};  // look for the broker's ack again soon
        }
        if (!shown_ || step.colour.r != shown_colour_.r || step.colour.g != shown_colour_.g ||
            step.colour.b != shown_colour_.b) {
            board::led::set(step.colour, kBrightness);
            shown_colour_ = step.colour;
            shown_ = true;
        }
        return now + static_cast<int64_t>(step.hold_ms) * 1000;
    }

    // Sets the LED again at the next update, after something else (a fixed LED mode) has driven it.
    void redraw() { shown_ = false; }

private:
    board::Status status_ = board::Status::Ok;
    bool show_ok_ = false;
    int64_t since_ = 0;
    board::Rgb shown_colour_{};
    bool shown_ = false;
};

// How long a restart after a configuration command waits at most for the broker's ack of its result.
constexpr int64_t kConfigRestartWaitUs = 3'000'000;

// The settings as stored now. The portal may have saved some since the start without a restart (one of
// its later steps failed), and a command stores whole groups. A group that cannot be read stays `known`.
settings::AllSettings stored_settings(settings::KvStore &store, const settings::AllSettings &known)
{
    const auto pick = [](const auto &loaded, const auto &fallback) {
        return loaded.store_failed || loaded.rejected ? fallback : loaded.value;
    };
    return {pick(settings::load_net(store, net::default_settings()), known.net),
            pick(settings::load_device(store, settings::DeviceSettings{}), known.device),
            pick(settings::load_mqtt(store, telemetry::default_settings()), known.mqtt),
            pick(settings::load_sensors(store, sensors::SensorSettings{}), known.sensors)};
}

// A configuration command over MQTT (settings/remote_config.h): checks it, stores what changed and
// answers on <base>/<id>/config/result. True when settings were stored: the board then restarts,
// like after saving in the portal.
bool handle_config_request(const telemetry::ConfigRequest &request, const settings::AllSettings &current,
                           settings::KvStore &store, settings::BoardFeatures features)
{
    const auto refuse = [](std::string_view detail) {
        ESP_LOGW(kTag, "configuration over MQTT refused: %.*s", static_cast<int>(detail.size()), detail.data());
        telemetry::publish_config_result(settings::config_result_json("refused", {}, {}, detail));
        return false;
    };
    // A retained command would come back at every connection, also after the portal changed the
    // same setting; commands are one-off.
    if (request.retained) {
        return refuse("retained commands are not taken: send it without the retain flag, and clear the retained one");
    }
    if (portal::is_open()) {
        return refuse("the setup portal is open");
    }
    if (ota::busy()) {
        return refuse("an update is running");
    }
    // The restart that applies a change would end the trial of a new firmware: the bootloader
    // returns to the previous one (docs/firmware/architecture.md, "Trial and rollback").
    if (ota::on_trial()) {
        return refuse("the firmware is on trial after an update; try again once it is confirmed");
    }
    const settings::ConfigChange change =
        settings::apply_config(request.payload, current, net::device_id(), features);
    if (!change.ok()) {
        const settings::ConfigError &first = change.errors.front();
        ESP_LOGW(kTag, "configuration over MQTT refused: %s %s", first.field.c_str(), first.message.c_str());
        telemetry::publish_config_result(settings::config_result_json("refused", {}, change.errors));
        return false;
    }
    if (change.changed.empty()) {
        ESP_LOGI(kTag, "configuration over MQTT: nothing changed");
        telemetry::publish_config_result(settings::config_result_json("unchanged", {}, {}));
        return false;
    }
    const bool stored = (!change.net_changed || !settings::save_net(store, change.value.net)) &&
                        (!change.device_changed || !settings::save_device(store, change.value.device)) &&
                        (!change.mqtt_changed || !settings::save_mqtt(store, change.value.mqtt)) &&
                        (!change.sensors_changed || !settings::save_sensors(store, change.value.sensors)) &&
                        (!change.forget_panel || !settings::save_panel_remembered(store, false)) &&
                        (!change.retry_loads || board::retry_loads() == ESP_OK);
    if (!stored) {
        ESP_LOGE(kTag, "configuration over MQTT: storing the settings failed");
        telemetry::publish_config_result(
            settings::config_result_json("failed", {}, {}, "storing the settings failed; some may have changed"));
        return false;
    }
    std::string list;
    for (const std::string &key : change.changed) {
        list += (list.empty() ? "" : ", ") + key;
    }
    ESP_LOGW(kTag, "configuration over MQTT: %s changed; restarting", list.c_str());
    telemetry::publish_config_result(settings::config_result_json("applied", change.changed, {}));
    return true;
}

// The LED mode's fixed colour (settings/led_command.h); kOff for mode "off".
board::Rgb mode_colour(settings::LedMode mode)
{
    switch (mode) {
    case settings::LedMode::Red:   return board::colour::kRed;
    case settings::LedMode::Green: return board::colour::kGreen;
    case settings::LedMode::Blue:  return board::colour::kBlue;
    case settings::LedMode::White: return board::colour::kWhite;
    case settings::LedMode::Status:
    case settings::LedMode::Off:   break;
    }
    return board::colour::kOff;
}

// The measuring command for the rails (settings/rail_command.h): switches the sensor rail (through the
// sensor task), the Qwiic rail (revision 1.0) and the radar's 5 V (2.0), starts a full refresh of the
// display, and answers on <base>/<id>/rails
// with the rails as they are now switched. Nothing is stored.
// App task only. Leave subsequent requests queued until this one completes.
bool g_rail_reply_pending = false;
bool g_pending_refresh = false;
std::string_view g_pending_wire;  // the wire test's result, empty without one

void publish_rail_result()
{
    if (sensors::rail_fault()) {
        telemetry::publish_rails(settings::config_result_json("failed", {}, {}, "sensor rail fault, check board"));
        g_rail_reply_pending = false;
        return;
    }
    const bool sensors_on = board::sensor_rail_on();
    if (!sensors::sensor_rail_applied(sensors_on)) {
        return;
    }
    g_rail_reply_pending = false;
    const std::optional<bool> qwiic_on =
        board::pins().qwiic_en != board::kNoPin ? std::optional<bool>(board::qwiic_rail_on()) : std::nullopt;
    const std::optional<bool> radar_on =
        board::pins().radar_en != board::kNoPin ? std::optional<bool>(board::radar_supply_on()) : std::nullopt;
    const std::string_view source =
        board::pins().cc_sense != board::kNoPin ? board::to_string(board::source_current()) : std::string_view{};
    telemetry::publish_rails(settings::rails_json(sensors_on, qwiic_on, radar_on, g_pending_refresh, source,
                                                  board::to_string(board::sensor_latch()), g_pending_wire));
}

void handle_rails_request(const telemetry::RailsRequest &request, bool board_known)
{
    // A retained command would switch the rails again at every connection, also after a restart.
    if (request.retained) {
        ESP_LOGW(kTag, "rail command over MQTT refused: retained");
        telemetry::publish_rails(settings::config_result_json(
            "refused", {}, {},
            "retained commands are not taken: send it without the retain flag, and clear the retained one"));
        return;
    }
    const auto command = settings::parse_rail_command(
        request.payload,
        settings::RailFeatures{.rails = board_known,
                               .qwiic = board::pins().qwiic_en != board::kNoPin,
                               .radar = board::pins().radar_en != board::kNoPin,
                               .display = display::working(),
                               .radar_power = board::radar_power_allowed(),
                               .radar_left_out = (board::loads_off() & board::load::kRadar) != 0,
                               .source = board::to_string(board::source_current()),
                               .gas_latch = board::revision() == board::Revision::R2_0,
                               .input_current = board::revision() == board::Revision::R2_0,
                               .loads_held = board::loads_held(),
                               .sensor_latch = board::to_string(board::sensor_latch()),
                               .no_radar = board::no_radar()});
    if (!command) {
        const settings::ConfigError &first = command.error().front();
        ESP_LOGW(kTag, "rail command over MQTT refused: %s %s", first.field.c_str(), first.message.c_str());
        telemetry::publish_rails(settings::config_result_json("refused", {}, command.error()));
        return;
    }
    if (sensors::rail_fault() && (command->sensors || command->qwiic.value_or(false) ||
                                  command->radar.value_or(false) || command->display_refresh)) {
        telemetry::publish_rails(settings::config_result_json("refused", {}, {}, "sensor rail fault, check board"));
        return;
    }
    // A restart during a trial returns the board to the previous firmware, and one during an update
    // loses the download: neither may be the price of a test.
    if ((command->cut_off || command->input_limit_ma) && (ota::busy() || ota::on_trial())) {
        telemetry::publish_rails(settings::config_result_json(
            "refused", {}, {}, "an update is running or on trial; test the cut-off once it is confirmed"));
        return;
    }
    if ((command->cut_off || command->input_limit_ma) && board::faulty(board::input_path())) {
        telemetry::publish_rails(settings::config_result_json(
            "refused", {}, {}, "the start's test found a fault between IO2 and the input switch; check R22 and C49"));
        return;
    }
    if (command->cut_off) {
        // The answer first: nothing runs afterwards.
        ESP_LOGW(kTag, "test: the unit switches itself off");
        telemetry::publish_rails("{\"result\":\"applied\",\"cut_off\":true}");
        vTaskDelay(pdMS_TO_TICKS(300));
        board::request_cut_off();
        return;
    }
    if (command->input_limit_ma) {
        board::test_input_limit(*command->input_limit_ma);
    }
    if (command->qwiic) {
        if (const esp_err_t err = board::set_qwiic_rail(*command->qwiic); err != ESP_OK) {
            ESP_LOGE(kTag, "Qwiic rail not switched: %s", esp_err_to_name(err));
            telemetry::publish_rails(settings::config_result_json(
                "failed", {}, {}, std::string("Qwiic rail not switched: ") + esp_err_to_name(err)));
            return;
        }
    }
    if (command->radar) {
        if (const esp_err_t err = board::set_radar_supply(*command->radar); err != ESP_OK) {
            ESP_LOGE(kTag, "radar 5 V not switched: %s", esp_err_to_name(err));
            telemetry::publish_rails(settings::config_result_json(
                "failed", {}, {}, std::string("radar 5 V not switched: ") + esp_err_to_name(err)));
            return;
        }
    }
    if (command->sensors) {
        sensors::set_sensor_rail(*command->sensors);  // the sensor task switches it within a second
    }
    if (command->gas_silent) {
        sensors::test_gas_silent(*command->gas_silent);
    }
    if (command->display_refresh) {
        display::refresh_full();
    }
    // The sensor task owns the actual transition. Acknowledge it only
    // after the command reaches the GPIO, without blocking OTA supervision.
    g_pending_refresh = command->display_refresh;
    g_pending_wire = command->radar_wire_test ? board::to_string(radar::wire_test()) : std::string_view{};
    g_rail_reply_pending = true;
    publish_rail_result();
}

// The LED mode (settings/led_command.h): sets `led_mode`, which the app task's loop shows, and
// answers on <base>/<id>/led. Nothing is stored.
void handle_led_request(const telemetry::LedRequest &request, bool board_known, settings::LedMode &led_mode)
{
    // A retained command would set the mode again at every connection, also after a restart.
    if (request.retained) {
        ESP_LOGW(kTag, "LED command over MQTT refused: retained");
        telemetry::publish_led(settings::config_result_json(
            "refused", {}, {},
            "retained commands are not taken: send it without the retain flag, and clear the retained one"));
        return;
    }
    const auto mode = settings::parse_led_mode(request.payload, board_known);
    if (!mode) {
        ESP_LOGW(kTag, "LED command over MQTT refused: %s", mode.error().c_str());
        telemetry::publish_led(settings::config_result_json("refused", {}, {}, mode.error()));
        return;
    }
    led_mode = *mode;
    // A warning, so that it reaches the log on MQTT.
    ESP_LOGW(kTag, "LED mode over MQTT: %s%s", settings::to_string(*mode).data(),
             *mode == settings::LedMode::Status || *mode == settings::LedMode::Off ? "" : " at full current");
    telemetry::publish_led(settings::led_json(*mode));
}

// There is no presence pin on J6. Allow a bare board to be commissioned
// without energizing a possible 3.3 V radar. Saving the form restarts the
// device, so only a fresh admission can enable either rail or the display.
void setup_only(const portal::Context &context)
{
    ESP_LOGW(kTag, "1.5 A USB-C: setup only. Untick Radar installed in the portal or use a stronger supply");
    // Loads are never switched on in this mode, but the supply is still judged: once it has offered
    // 3 A for five seconds, a restart gives the unit a normal start. Not while someone uses the portal.
    const auto wait_button = [] {
        for (;;) {
            if (const auto event = board::button::wait(pdMS_TO_TICKS(1000))) {
                return *event;
            }
            if (!portal::is_open() && board::stable_source() == board::SourceCurrent::A3_0) {
                ESP_LOGW(kTag, "the supply offers 3 A now; restarting");
                esp_restart();
            }
        }
    };
    if (net::wifi_configured(context.net)) {
        // Never reopen a configured device's portal without a physical request.
        while (wait_button() != board::ButtonEvent::LongPress) {
        }
    }
    auto wifi = context.net;
    wifi.ssid = {};
    wifi.password = {};
    board::mark_wifi_start();
    ESP_ERROR_CHECK(net::start(wifi));
    for (;;) {
        if (const esp_err_t err = portal::open(context); err != ESP_OK) {
            ESP_LOGE(kTag, "setup portal not opened: %s", esp_err_to_name(err));
        }
        for (;;) {
            const auto event = wait_button();
            if (event == board::ButtonEvent::LongPress) {
                break;
            }
            if (event == board::ButtonEvent::ShortPress && portal::is_open()) {
                portal::close();
            }
        }
    }
}

// Forgets the dedicated USB-A charger and restarts. Returns only if that could not be stored.
void clear_dedicated(settings::NvsStore &store)
{
    if (store.set(settings::key::kDedicatedUsbA, "0") && store.commit()) {
        ESP_LOGW(kTag, "dedicated USB-A charger mode cleared");
        esp_restart();
    }
    ESP_LOGE(kTag, "could not clear charger mode, keep this device on a rated supply");
}

// After several starts in a row that did not last a minute, wait with everything off before the
// next one (board/start_guard.h), with three short yellow flashes every 3 s if the status LED is on.
// A press of BOOT starts at once; a long one also clears the dedicated charger, as in qualify_power.
void wait_after_failed_starts(settings::NvsStore &store, bool dedicated, bool led)
{
    const uint32_t delay_s = board::start_delay_s();
    if (delay_s == 0) {
        return;
    }
    ESP_LOGW(kTag, "%u starts in a row did not last a minute: waiting %" PRIu32
                   " s before the loads go on. Check the supply; a press of BOOT starts at once",
             static_cast<unsigned>(board::failed_starts()), delay_s);
    const int64_t end = esp_timer_get_time() + static_cast<int64_t>(delay_s) * 1'000'000;
    std::optional<board::ButtonEvent> pressed;
    for (unsigned step = 0; !pressed && esp_timer_get_time() < end; ++step) {
        const bool flash = led && step % 20 < 6 && step % 2 == 0;  // steps of 150 ms
        board::led::set(flash ? board::colour::kYellow : board::colour::kOff, kBrightness);
        pressed = board::button::wait(pdMS_TO_TICKS(150));
    }
    board::led::off();
    if (pressed == board::ButtonEvent::LongPress && dedicated) {
        clear_dedicated(store);
    }
}

// Give the USB monitor time to see a host. Five seconds when the override is saved
// also leaves time for a three-second BOOT press after reset (not during strapping).
// A quiet port cannot prove that a charger is attached.
void qualify_power(settings::NvsStore &store, bool dedicated, bool no_radar)
{
    if (dedicated) {
        const int64_t end = esp_timer_get_time() + 5000000;
        while (esp_timer_get_time() < end) {
            if (board::button::wait(pdMS_TO_TICKS(50)) == board::ButtonEvent::LongPress) {
                clear_dedicated(store);
                dedicated = false;
                break;
            }
        }
    } else {
        // The test of the input current's path (0.25 s at most), then CC settling and five 10 ms samples,
        // with scheduling slack.
        vTaskDelay(pdMS_TO_TICKS(400));
    }
    // Report startup and successful restoration from the app task, never the
    // time-critical source monitor. The CC class is a snapshot, not a current reading.
    const auto log_power = [](board::PowerMode mode) {
        const auto source = board::to_string(board::source_current());
        const auto policy = board::to_string(mode);
        ESP_LOGI(kTag, "USB class %.*s, mode %.*s", static_cast<int>(source.size()), source.data(),
                 static_cast<int>(policy.size()), policy.data());
    };
    const auto initial = board::admit_power(dedicated, no_radar, false);
    log_power(initial);
    bool search = !dedicated;  // for a USB-A charger, once per start
    if (initial == board::PowerMode::Restricted) {
        // Keep looking: the first decision may have met a charger that was still sending its offers, or
        // one that raises its offer later. Only a lockout waits for the plug.
        const bool retry = !board::locked_out();
        ESP_LOGW(kTag, "USB programming only: %s",
                 retry ? "waiting for a supply that stays the same for 5 s" : "check the supply, then disconnect it");
        for (;;) {
            const auto wait = retry ? pdMS_TO_TICKS(100) : portMAX_DELAY;
            if (board::button::wait(wait) == board::ButtonEvent::LongPress && dedicated && !board::charger_found()) {
                clear_dedicated(store);
                dedicated = false;
            }
            if (retry && search) {
                const auto found = board::find_charger();
                search = found == board::ChargerSearch::NotYet;
                if (found == board::ChargerSearch::Found) {
                    ESP_LOGI(kTag, "a USB-A wall charger");
                    dedicated = true;
                }
            }
            if (retry) {
                const auto restored = board::admit_power(dedicated, no_radar, true);
                if (restored != board::PowerMode::Restricted) {
                    log_power(restored);
                    return;
                }
            }
        }
    }
}

}  // namespace

extern "C" void app_main()
{
    board::recover_usb_lines();
    ESP_ERROR_CHECK(ota::supervise_trial());
    diagnostics::init();
    log_banner();
    diagnostics::report_previous_boot();

    // Never auto-erase the enrolled identity on NVS errors. Keep USB flashing
    // available without enabling revision-specific outputs, Wi-Fi or the portal.
    if (nvs_flash_init() != ESP_OK || board::init() != ESP_OK) {
        ESP_LOGE(kTag, "storage or board initialization failed, check hardware before programming");
        return;
    }
    const bool board_known = board::revision() != board::Revision::Unknown;
    // No update older than the first firmware that knows this board, not even a forced one.
    ota::set_version_floor(board::min_firmware(board::revision()));
    ota::set_board(board::revision_bit(board::revision()), kBoardMarker);
    ESP_ERROR_CHECK(board::led::init());
    ESP_ERROR_CHECK(board::button::init());
    // A version that failed its trial is remembered, before the first update command can arrive.
    ota::init();

    // Settings: stored ones (from the portal, step 7) take precedence over the build defaults.
    static settings::NvsStore store;
    if (const esp_err_t err = store.open(); err != ESP_OK) {
        ESP_LOGE(kTag, "settings storage not available: %s", esp_err_to_name(err));
    }
    const auto device = settings::load_device(store, settings::DeviceSettings{});
    log_loaded("device", device);
    if (board::pins().cc_sense != board::kNoPin) {
        board::set_input_limit(device.value.input_limit_ma);
        const bool valid = !device.store_failed && !device.rejected;
        // Unreadable settings count as a radar that may be fitted: its power stays reserved.
        qualify_power(store, valid && device.value.dedicated_usb_a, valid && !device.value.radar_installed);
    }
    ESP_LOGI(kTag, "device %s, name \"%.*s\"", net::device_id(),
             static_cast<int>(settings::display_name(device.value, net::device_id()).size()),
             settings::display_name(device.value, net::device_id()).data());
    const auto network = settings::load_net(store, net::default_settings());
    log_loaded("network", network);
    const auto mqtt = settings::load_mqtt(store, telemetry::default_settings());
    log_loaded("MQTT", mqtt);
    const auto sensor_settings = settings::load_sensors(store, sensors::SensorSettings{});
    log_loaded("sensor", sensor_settings);
    if (has_display_lines()) {
        const auto remembered = settings::load_panel_remembered(store);
        if (!remembered) {
            ESP_LOGE(kTag, "whether a display panel is fitted could not be read");
        }
        g_panel_remembered = remembered.value_or(false);
    }
    const board::BoardParts parts = board::parts(board::revision());
    const bool has_radar_switch = board::pins().radar_en != board::kNoPin;
    static portal::Context portal_context;
    portal_context.store = &store;
    portal_context.net = network.value;
    portal_context.device = device.value;
    portal_context.mqtt = mqtt.value;
    portal_context.sensors = sensor_settings.value;
    portal_context.mqtt_connected = telemetry::connected;
    portal_context.display_present = display::working;  // false on a board without, or with no panel plugged in
    portal_context.display_failed = [] { return display::startup() == display::Startup::PowerUnknown; };
    portal_context.panel_remembered = [] { return g_panel_remembered.load(); };
    portal_context.firmware_version = esp_app_get_description()->version;
    portal_context.build_id = diagnostics::build_id();
    portal_context.board_revision = board::to_string(board::revision()).data();  // a string literal
    portal_context.light_sensor = parts.light_sensor;
    portal_context.microphone = parts.microphone;
    portal_context.radar = has_radar_switch;
    portal_context.input_current = board::revision() == board::Revision::R2_0;
    portal_context.pressure_sensor = parts.pressure_sensor.data();  // a string literal
    if (board::active_power() == board::PowerMode::SetupOnly) {
        portal_context.setup_only = true;
        setup_only(portal_context);
        return;
    }
    if (board::pins().cc_sense != board::kNoPin) {
        // Only now: a unit that switches nothing on (restricted, setup only) has nothing to wait for.
        // Nor does one whose loads are held off after it switched itself off (board/input_current.h).
        if (!board::loads_held()) {
            wait_after_failed_starts(store, device.value.dedicated_usb_a, device.value.status_led);
        }
    }
    if (!board::loads_held()) {
        board::start_begins();
    }
    const board::LoadMask loads_off =
        board::loads_held() ? board::LoadMask{0}
                            : board::plan_loads(loads_in_use(device.value, sensor_settings.value, has_radar_switch));
    // The e-paper display, on a board that has one: the start screen until the first values.
    bool has_display = false;
    if (board::loads_held()) {
        ESP_LOGW(kTag, "the unit switched itself off before: display, sensors and tag scan stay off");
    } else if ((loads_off & board::load::kDisplay) != 0) {
        ESP_LOGW(kTag, "display not started: the supply is too weak");
    } else if (const esp_err_t err = display::start(display::Settings{device.value.display_refresh_s, g_panel_remembered}); err == ESP_OK) {
        has_display = true;
        display::show(display::start_screen(settings::display_name(device.value, net::device_id()),
                                            esp_app_get_description()->version));
        // The panel driver bounds each attempt. Do not overlap the first boost
        // cycle with charging the sensor and radar rails or starting the radio.
        // Reset, activation, refresh, late release, supply check and sleep waits allow 21 s in total.
        // This task is not yet under the task watchdog, so 5 s more than its interval as the outer
        // bound for a stalled bus.
        // A display that fails here is given up by its own task; the board starts without it.
        constexpr int kDisplayWaitS = CONFIG_ESP_TASK_WDT_TIMEOUT_S + 5;
        const int64_t deadline = esp_timer_get_time() + kDisplayWaitS * 1000000LL;
        while (display::startup() == display::Startup::Pending) {
            if (esp_timer_get_time() >= deadline) {
                ESP_LOGE(kTag, "display: first refresh not finished after %d s, starting without waiting for it",
                         kDisplayWaitS);
                break;
            }
            vTaskDelay(pdMS_TO_TICKS(20));
        }
        // The first refresh is the first test of a charger of unknown strength, with everything else off.
        board::first_refresh_done();
        board::tend_load_plan(static_cast<uint32_t>(esp_timer_get_time() / 1'000'000));
        if (display::startup() == display::Startup::PowerUnknown) {
            ESP_LOGE(kTag, "display fault, starting without the display");
        }
    } else if (err != ESP_ERR_NOT_SUPPORTED) {
        ESP_LOGE(kTag, "display not started: %s", esp_err_to_name(err));
    }
    board::first_refresh_done();  // or there was none
    // Held off after a fault: the sensor task then only reports it (board/sensor_latch.h).
    if (board::pins().cc_sense != board::kNoPin && board::sensor_latch() == board::SensorLatch::None &&
        !board::loads_held()) {
        if (const esp_err_t err = board::set_sensor_rail(true); err != ESP_OK) {
            // The supply was withdrawn in this moment. A plain restart decides again: an abort here
            // would write a crash dump for it.
            ESP_LOGE(kTag, "sensor supply not switched on: %s; restarting", esp_err_to_name(err));
            vTaskDelay(pdMS_TO_TICKS(1000));
            esp_restart();
        }
        vTaskDelay(pdMS_TO_TICKS(1000));  // SCD41 power-up before Wi-Fi startup
    }
    // The sensor task also checks time since rail enable on later restarts.
    if (board_known) {
        ESP_ERROR_CHECK(sensors::start_task(sensor_settings.value));
    }
    // Only with "Radar installed", so that an empty connector never gets 5 V, and not with a supply held
    // off after a fault: then the radar's 5 V stays off as well.
    const bool radar_expected = has_radar_switch && device.value.radar_installed;
    // Also where a weak charger leaves the 5 V out: the 3.3 V module cannot be switched alone, and
    // the 5 V are refused in board::set_radar_supply().
    if (radar_expected && (board::radar_power_allowed() || (board::loads_off() & board::load::kRadar) != 0) &&
        board::sensor_latch() == board::SensorLatch::None) {
        if (const esp_err_t err = radar::start(); err != ESP_OK) {
            ESP_LOGE(kTag, "radar reader not started: %s", esp_err_to_name(err));
        }
        if (board::charger_found()) {
            vTaskDelay(pdMS_TO_TICKS(3000));  // of unknown strength: not together with the radio's start
            board::tend_load_plan(static_cast<uint32_t>(esp_timer_get_time() / 1'000'000));
        }
    }
    const settings::AllSettings all_settings{network.value, device.value, mqtt.value, sensor_settings.value};

    board::mark_wifi_start();
    const esp_err_t wifi = net::start(network.value);
    if (wifi != ESP_OK) {
        ESP_LOGE(kTag, "Wi-Fi not started: %s", esp_err_to_name(wifi));  // the sensors keep running
    }
    const std::string display_name(settings::display_name(device.value, net::device_id()));
    if (!telemetry::mqtt_configured(mqtt.value)) {
        diagnostics::set_forward_level(diagnostics::LogLevel::None);  // nowhere to send them
    }
    telemetry::set_boot_report(boot_report(display_name));
    // With the display's setting on a board that has display lines (whether its panel is plugged in
    // is not known this early).
    // The light sensor's and the microphone's settings by the board's revision, not by whether the
    // parts answer: a broken part can still be switched off (board::parts()).
    const auto features = [parts, has_radar_switch](bool display) {
        return settings::BoardFeatures{.display = display, .light_sensor = parts.light_sensor,
                                       .microphone = parts.microphone,
                                       .input_current = board::revision() == board::Revision::R2_0,
                                       .panel = has_display_lines(),
                                       .panel_remembered = g_panel_remembered,
                                       .radar = has_radar_switch,
                                       .loads_left_out = board::loads_off() != 0};
    };
    telemetry::set_config_report(settings::config_json(all_settings, net::device_id(), features(has_display)));
    bool dump_erased = false;
    // After an update, the new firmware is on trial until it has shown it works (ota/logic.h).
    bool on_trial = ota::on_trial();
    if (on_trial) {
        ESP_LOGW(kTag, "firmware %s is on trial after an update", esp_app_get_description()->version);
    }
    const telemetry::Identity identity{net::device_id(), display_name, esp_app_get_description()->version,
                                       std::string(board::to_string(board::revision())), parts.light_sensor,
                                       parts.microphone, has_radar_switch, radar_expected,
                                       board::revision() == board::Revision::R2_0};
    const auto start_mqtt = [&] {
        if (const esp_err_t err = telemetry::start(mqtt.value, identity, device.value.mqtt_config); err != ESP_OK) {
            ESP_LOGE(kTag, "MQTT not started: %s", esp_err_to_name(err));
        }
    };
    // With a broker set, the client starts once Wi-Fi has an address (in the loop below): started
    // before, its first attempt fails with "Host is unreachable", an error line at every start.
    bool mqtt_waits_for_wifi = false;
    if (wifi == ESP_OK) {
        if (telemetry::mqtt_configured(mqtt.value)) {
            mqtt_waits_for_wifi = true;
        } else {
            start_mqtt();  // says that no broker is configured
        }
    }
    // The Bluetooth tag scan, if switched on in the portal and there is a broker to tell.
    bool tag_scan = false;
    // Not with Wi-Fi power save off (settings::radio_conflict; the portal and MQTT refuse that).
    if (board_known && !board::loads_held() && device.value.tag_scan && wifi == ESP_OK && telemetry::mqtt_configured(mqtt.value) &&
        !settings::radio_conflict(device.value, network.value)) {
        if (const esp_err_t err = ble::start(); err != ESP_OK) {
            ESP_LOGE(kTag, "Bluetooth tag scan not started: %s", esp_err_to_name(err));
        } else {
            tag_scan = true;
        }
    }
    if (device.value.status_led) {
        led_self_test();  // not with the LED switched off: a restart at night stays dark
    }

    // Setup mode (captive portal): on first boot, i.e. with no network configured, and on a long
    // press of the BOOT button; a short press closes it.
    const auto open_portal = [] {
        if (const esp_err_t err = portal::open(portal_context); err != ESP_OK) {
            ESP_LOGE(kTag, "setup portal not opened: %s", esp_err_to_name(err));
        }
    };
    if (wifi == ESP_OK && !net::wifi_configured(network.value)) {
        open_portal();
    }

    int64_t next_heartbeat = esp_timer_get_time();
    // The first message after one full interval, so it averages a full interval of readings.
    const int64_t publish_interval_us = static_cast<int64_t>(mqtt.value.publish_interval_s) * 1'000'000;
    int64_t next_publish = esp_timer_get_time() + publish_interval_us;
    int64_t next_log_check = 0;
    int64_t next_tags = 0;       // set when the scan starts
    // The display's values, from the snapshot of each publish interval: as shown, so that the next
    // ones are steadied against them. The panel is only refreshed when a shown digit changes, and
    // at most once per refresh interval (display/refresh_policy.h).
    display::Values display_values;
    bool display_has_values = false;
    bool scan_wanted = false;
    bool scan_paused = false;  // for a refresh of the display
    int64_t show_status_until = 0;
    int64_t send_started = 0;
    bool send_flash = false;
    board::Status shown = board::Status::Ok;
    int64_t settled_at = esp_timer_get_time() + board::StartGuard::kSettledS * 1'000'000LL;
    bool settled = false;
    int64_t next_panel_note = 0;
    int64_t config_restart_at = 0;  // set once a configuration command has stored new settings
    StatusLed status_led;
    settings::LedMode led_mode = settings::LedMode::Status;
    bool led_mode_shown = false;
    net::OfflineGuard offline_guard;

    // From here on, the task watchdog restarts the device (with a core dump) if this loop hangs
    // for longer than CONFIG_ESP_TASK_WDT_TIMEOUT_S.
    ESP_ERROR_CHECK(esp_task_wdt_add(nullptr));

    display::runtime_ready();
    for (;;) {
        esp_task_wdt_reset();
        const int64_t now = esp_timer_get_time();
        if (now >= next_heartbeat) {
            // Stack: the least this task has had left since it started (bytes in ESP-IDF), so the
            // first line already covers the start-up (ota::init reads flash with a large frame).
            ESP_LOGI(kTag, "alive, uptime %" PRId64 " s, free heap %" PRIu32 " bytes, app task stack never used %u bytes",
                     now / 1'000'000, esp_get_free_heap_size(),
                     static_cast<unsigned>(uxTaskGetStackHighWaterMark(nullptr)));
            next_heartbeat += kHeartbeatPeriodUs;
        }

        if (now >= next_log_check) {
            if (mqtt_waits_for_wifi && net::connected()) {
                mqtt_waits_for_wifi = false;
                start_mqtt();
            }
            forward_log_lines();
            if (const auto level = telemetry::take_log_level_request()) {
                diagnostics::set_forward_level(*level);
                ESP_LOGI(kTag, "log lines over MQTT from level %c on (until restart)",
                         *level == diagnostics::LogLevel::None ? '-' : diagnostics::level_letter(*level));
            }
            // The core dump stays in flash until the boot report that carries it is delivered.
            if (!dump_erased && telemetry::boot_report_delivered() && diagnostics::has_crash_dump()) {
                board::pause_radar_supply(board::RadarPause::CrashDump, true);
                const esp_err_t erased = diagnostics::erase_crash_dump();
                board::pause_radar_supply(board::RadarPause::CrashDump, false);
                if (erased == ESP_OK) {
                    ESP_LOGI(kTag, "core dump reported over MQTT and erased");
                }
                dump_erased = true;
            }
            // An update command over MQTT.
            // Retained ones too: a retained command names the firmware this board should run. It is
            // refused while the new firmware is on trial, is "current" once it runs, and its "force"
            // is ignored (ota/logic.h), so it installs each version at most once.
            if (const auto request = telemetry::take_update_request()) {
                if (const auto command = ota::parse_update_command(request->payload, request->retained)) {
                    ota::start_from_url(*command, telemetry::publish_update_status);
                } else {
                    telemetry::publish_update_status(ota::status_json(
                        "refused", std::nullopt, "expected \"<http(s) URL>\" or \"<URL> force\""));
                }
            }
            // A configuration command over MQTT; after one that stored settings, the restart, once the
            // broker has the result (or after a few seconds without).
            if (config_restart_at != 0) {
                if (telemetry::config_result_delivered() || now >= config_restart_at) {
                    ESP_LOGI(kTag, "restarting with the new settings");
                    esp_restart();
                }
            } else if (const auto request = telemetry::take_config_request()) {
                // The display's setting only while there is a display (not after its panel was given up).
                if (handle_config_request(*request, stored_settings(store, all_settings), store, features(display::working()))) {
                    config_restart_at = now + kConfigRestartWaitUs;
                }
            }
            // The measuring command for the rails: also while a restart is waiting, it changes nothing stored.
            if (g_rail_reply_pending) {
                publish_rail_result();
            } else if (const auto request = telemetry::take_rails_request()) {
                handle_rails_request(*request, board_known);
            }
            if (const auto request = telemetry::take_led_request()) {
                handle_led_request(*request, board_known, led_mode);
                led_mode_shown = false;  // the new mode is set below
            }
            // Once per unit: from now on a panel that does not answer after a start is a fault. Never
            // again in a run that began with the note, so that forgetting it lasts until the restart.
            if (!g_panel_remembered && display::panel_worked() && now >= next_panel_note) {
                if (settings::save_panel_remembered(store, true)) {
                    ESP_LOGE(kTag, "the display panel could not be remembered");
                    next_panel_note = now + 600'000'000;
                } else {
                    g_panel_remembered = true;
                    ESP_LOGI(kTag, "display panel remembered: from now on one that does not answer is a fault");
                }
            }
            publish_presence(radar_expected, false);
            if (ota::busy()) {
                board::end_input_limit_test();
            }
            board::tend_cut_off(net::time_synced(), !portal::is_open() && !ota::busy() && !on_trial);
            if (!settled && !board::loads_held() && now >= settled_at) {
                settled = board::start_settled();
                settled_at = now + 600'000'000;  // the next try, if it could not be stored
            }
            if (!board::loads_held()) {
                board::tend_load_plan(static_cast<uint32_t>(now / 1'000'000));
            }
            const auto uptime_s = static_cast<uint32_t>(now / 1'000'000);
            const bool healthy = ota::trial_healthy(telemetry::mqtt_configured(mqtt.value), telemetry::connected(),
                                                    net::wifi_configured(network.value), net::connected());
            if (offline_guard.restart_due(uptime_s, healthy, portal::is_open() || ota::busy())) {
                ESP_LOGE(kTag, "offline for %u minutes; restarting",
                         static_cast<unsigned>(net::OfflineGuard::kRestartAfterS / 60));
                esp_restart();
            }
            if (on_trial && ota::report_trial_health(healthy)) {
                on_trial = false;
                telemetry::confirm_boot_report();
                telemetry::publish_update_status(
                    ota::status_json("confirmed", std::nullopt, esp_app_get_description()->version));
            }
            if (tag_scan) {
                // Not next to the setup portal's access point, not during an update, and not on a
                // charger that is too weak for it.
                const bool wanted = !portal::is_open() && !ota::busy() && (board::loads_off() & board::load::kScan) == 0;
                if (wanted != scan_wanted) {
                    scan_wanted = wanted;
                    scan_paused = false;
                    ble::set_scanning(wanted);
                    board::load_active(board::load::kScan, wanted);
                    if (wanted) {
                        ble::take_report(uptime_s, g_tag_report);  // the window starts with the scan
                        next_tags = now + static_cast<int64_t>(telemetry::kTagReportIntervalS) * 1'000'000;
                    }
                }
                if (scan_wanted && !scan_paused && !ble::scanning() && uptime_s % 10 == 0) {
                    ble::set_scanning(true);  // the last attempt failed
                }
                if (scan_wanted && ble::take_new_tag()) {
                    next_tags = std::min(next_tags, now + kNewTagDelayUs);
                }
            }
            next_log_check = now + kLogCheckPeriodUs;
        }

        if (scan_wanted && !scan_paused && now >= next_tags) {
            publish_tags();
            next_tags = now + static_cast<int64_t>(telemetry::kTagReportIntervalS) * 1'000'000;
        }

        if (now >= next_publish) {
            // Taking the snapshot starts the next averaging window, with or without a broker: every
            // message averages one interval. The display shows the values of the same snapshot, so
            // the screen and the broker agree, also on a board that is offline.
            const sensors::SensorSnapshot snapshot = sensors::take_snapshot();
            if (has_display) {
                display_values = display::to_values(snapshot, display_values);
                display_has_values = true;
            }
            if (publish(snapshot, display_name, mqtt.value.state_message) &&
                board::shows_send_flash(shown, device.value.status_led)) {
                send_started = now;
                send_flash = true;
            }
            publish_presence(radar_expected, true);
            next_publish += publish_interval_us;
        }

        board::StatusInputs status;
        status.updating = ota::busy();
        status.setup_open = portal::is_open();
        status.wifi_connected = net::connected();
        status.broker_configured = telemetry::mqtt_configured(mqtt.value);
        status.broker_connected = telemetry::connected();
        status.sensors_working = board_known && sensors::working();  // unknown board: no sensors
        status.supply_weak = board::charger_weak();
        status.display_left_out = (board::loads_off() & board::load::kDisplay) != 0;
        status.display_working = display::startup() != display::Startup::PowerUnknown;
        const bool asked = now < show_status_until;
        shown = board::shown_status(status, device.value.status_led, asked);
        if (send_flash) {
            send_flash = board::send_flash_on(static_cast<uint32_t>((now - send_started) / 1000),
                                              telemetry::state_delivered());
        }
        int64_t next_led = std::numeric_limits<int64_t>::max();
        if (led_mode == settings::LedMode::Status) {
            next_led = status_led.update(shown, asked, send_flash, now);
        } else if (!led_mode_shown) {
            // A fixed colour covers the status pattern, also with the status LED switched off.
            board::led::set_full(mode_colour(led_mode));
            led_mode_shown = true;
            status_led.redraw();  // for the return to mode "status"
        }
        if (has_display) {
            // The refresh is one of the two largest loads: between two messages, without the tag scan. The
            // messages keep their time; the refresh is the one that waits.
            const int64_t last_publish = next_publish - publish_interval_us;
            const bool quiet = display::quiet_for_refresh(static_cast<uint32_t>((now - last_publish) / 1000),
                                                          static_cast<uint32_t>(publish_interval_us / 1000));
            // Somebody is waiting for the setup and update screens.
            const bool go = display::refresh_waiting() && (quiet || status.setup_open || status.updating);
            if (const bool pause = go || display::refreshing(); scan_wanted && pause != scan_paused) {
                scan_paused = pause;
                ble::set_scanning(!pause);  // still counts as a load that is on: it is the next to go in a sag
            }
            display::allow_refresh(go);
            // Every pass: the display takes a screen that is the one it has as "nothing new".
            display::show(display_screen(status, display_name, display_has_values ? &display_values : nullptr));
        }

        int64_t until = std::min({next_heartbeat, next_publish, next_log_check, next_led});
        if (show_status_until > now) {
            until = std::min(until, show_status_until);
        }
        if (scan_wanted && !scan_paused) {
            until = std::min(until, next_tags);
        }
        if (display::refresh_waiting() || display::refreshing()) {
            until = std::min(until, now + 100'000);
        }
        const TickType_t wait = pdMS_TO_TICKS(std::max<int64_t>(until - now, 0) / 1000) + 1;
        const auto event = board::button::wait(wait);
        if (!event) {
            continue;
        }
        switch (*event) {
        case board::ButtonEvent::ShortPress:
            if (portal::is_open()) {
                ESP_LOGI(kTag, "short press: closing the setup portal");
                portal::close();
                break;
            }
            if (board::loads_held()) {
                // The restart would end an update or the trial of a new firmware.
                if (ota::busy() || on_trial) {
                    ESP_LOGW(kTag, "the loads stay off until the update is confirmed; press BOOT again then");
                } else {
                    board::release_loads();
                }
            }
            ESP_LOGI(kTag, "short press: showing the status");
            show_status_until = esp_timer_get_time() + kShowStatusUs;
            break;
        case board::ButtonEvent::LongPress:
            ESP_LOGI(kTag, "long press: opening the setup portal");
            open_portal();
            break;
        }
    }
}

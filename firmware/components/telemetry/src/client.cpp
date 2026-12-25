#include "telemetry/client.h"

#include <atomic>
#include <mutex>
#include <string_view>
#include <utility>

#include "esp_check.h"
#include "esp_log.h"
#include "freertos/FreeRTOS.h"
#include "mqtt_client.h"
#include "sdkconfig.h"

#include "telemetry/payload.h"

namespace telemetry {

namespace {

constexpr const char *kTag = "mqtt";

// The broker publishes the last will after 1.5 keepalive intervals of silence: with 30 s, a
// vanished device shows as "offline" after 45 s at the latest.
constexpr int kKeepaliveS = 30;

MqttSettings g_settings;  // kept for the life of the program: the client keeps the pointers
Identity g_identity;
std::string g_state_topic;
std::string g_diag_topic;
std::string g_status_topic;
std::string g_ha_status_topic;
esp_mqtt_client_handle_t g_client = nullptr;
std::atomic<bool> g_connected{false};
std::atomic<uint32_t> g_connection_losses{0};  // since start, for the state message
std::string g_boot_topic;
std::string g_log_topic;
std::string g_ble_topic;
std::string g_presence_topic;
std::string g_log_level_topic;
std::mutex g_boot_lock;
std::string g_boot_report;  // under g_boot_lock
std::atomic<int> g_boot_msg_id{-1};
std::atomic<bool> g_boot_delivered{false};
std::atomic<int> g_log_level_request{-1};  // a diagnostics::LogLevel, or -1
std::string g_update_topic;
std::string g_update_status_topic;
portMUX_TYPE g_update_lock = portMUX_INITIALIZER_UNLOCKED;
UpdateRequest g_update_request;  // under g_update_lock
bool g_update_requested = false;
bool g_subscribe_config = false;
std::string g_config_topic;
std::string g_config_set_topic;
std::string g_config_result_topic;
std::mutex g_config_lock;
std::string g_config_report;  // under g_config_lock
portMUX_TYPE g_config_request_lock = portMUX_INITIALIZER_UNLOCKED;
ConfigRequest g_config_request;  // under g_config_request_lock
bool g_config_requested = false;
std::atomic<int> g_config_result_msg_id{-1};
std::atomic<bool> g_config_result_acked{false};
std::string g_rails_set_topic;
std::string g_rails_topic;
portMUX_TYPE g_rails_request_lock = portMUX_INITIALIZER_UNLOCKED;
RailsRequest g_rails_request;  // under g_rails_request_lock
bool g_rails_requested = false;
std::string g_led_set_topic;
std::string g_led_topic;
portMUX_TYPE g_led_request_lock = portMUX_INITIALIZER_UNLOCKED;
LedRequest g_led_request;  // under g_led_request_lock
bool g_led_requested = false;

// The client reconnects on its own, every 10 s; its error is logged once per outage.
std::atomic<bool> g_outage_logged{false};

// The broker's acknowledgement of the last diagnostic message (the interval's last message). The ack
// can in principle arrive before publish_diag() has stored the message ID, so an ack for an unknown
// ID is kept as well.
std::atomic<int> g_state_msg_id{-1};
std::atomic<bool> g_state_acked{false};
std::atomic<int> g_other_ack_id{-1};

void publish_discovery()
{
    const auto messages = discovery_messages({g_settings.ha_prefix.view(), g_settings.base_topic.view(),
                                              g_identity.device_id, g_identity.name, g_identity.firmware_version,
                                              g_identity.board_revision, g_identity.light_sensor,
                                              g_identity.microphone, g_identity.radar_connector,
                                              g_identity.radar_expected, g_identity.supply_faults});
    for (const auto &m : messages) {
        esp_mqtt_client_enqueue(g_client, m.topic.c_str(), m.payload.data(), static_cast<int>(m.payload.size()), 1,
                                1, true);
    }
    ESP_LOGI(kTag, "Home Assistant discovery: %u messages queued", static_cast<unsigned>(messages.size()));
}

void on_event(void *, esp_event_base_t, int32_t id, void *data)
{
    const auto *event = static_cast<const esp_mqtt_event_t *>(data);
    switch (static_cast<esp_mqtt_event_id_t>(id)) {
    case MQTT_EVENT_CONNECTED:
        g_connected = true;
        g_outage_logged = false;
        ESP_LOGI(kTag, "connected to %s:%u", g_settings.host.c_str(), g_settings.port);
        esp_mqtt_client_enqueue(g_client, g_status_topic.c_str(), kOnline.data(), static_cast<int>(kOnline.size()), 1,
                                1, true);
        if (g_settings.ha_discovery) {
            esp_mqtt_client_subscribe_single(g_client, g_ha_status_topic.c_str(), 1);
            publish_discovery();
        }
        esp_mqtt_client_subscribe_single(g_client, g_log_level_topic.c_str(), 1);
        esp_mqtt_client_subscribe_single(g_client, g_update_topic.c_str(), 1);
        if (g_subscribe_config) {
            esp_mqtt_client_subscribe_single(g_client, g_config_set_topic.c_str(), 1);
            esp_mqtt_client_subscribe_single(g_client, g_rails_set_topic.c_str(), 1);
            esp_mqtt_client_subscribe_single(g_client, g_led_set_topic.c_str(), 1);
        }
        {
            const std::lock_guard<std::mutex> lock(g_config_lock);
            if (!g_config_report.empty()) {
                esp_mqtt_client_enqueue(g_client, g_config_topic.c_str(), g_config_report.data(),
                                        static_cast<int>(g_config_report.size()), 1, 1, true);
            }
        }
        {
            const std::lock_guard<std::mutex> lock(g_boot_lock);
            if (!g_boot_report.empty() && !g_boot_delivered) {
                g_boot_msg_id = esp_mqtt_client_enqueue(g_client, g_boot_topic.c_str(), g_boot_report.data(),
                                                        static_cast<int>(g_boot_report.size()), 1, 1, true);
            }
        }
        break;
    case MQTT_EVENT_PUBLISHED:
        if (event->msg_id >= 0 && event->msg_id == g_boot_msg_id) {
            g_boot_delivered = true;
            ESP_LOGI(kTag, "boot report delivered");
        } else if (event->msg_id > 0 && event->msg_id == g_state_msg_id) {
            g_state_acked = true;
        } else if (event->msg_id > 0 && event->msg_id == g_config_result_msg_id) {
            g_config_result_acked = true;
        } else {
            g_other_ack_id = event->msg_id;
        }
        break;
    case MQTT_EVENT_DISCONNECTED:
        if (g_connected.exchange(false)) {
            ++g_connection_losses;
            ESP_LOGW(kTag, "disconnected; reconnecting in the background");
        }
        break;
    case MQTT_EVENT_DATA: {
        // Home Assistant announces "online" on its status topic after a restart: discovery again.
        const std::string_view topic(event->topic, static_cast<std::size_t>(event->topic_len));
        const std::string_view payload(event->data, static_cast<std::size_t>(event->data_len));
        if (g_settings.ha_discovery && topic == g_ha_status_topic && payload == "online") {
            publish_discovery();
        } else if (topic == g_update_topic && !payload.empty()) {
            // Retained commands are taken too: one names the firmware the board should run, and the
            // board neither installs the running version again nor "force" from a retained command
            // (ota/logic.h). An empty message removes a retained one from the broker: no command.
            UpdateRequest request{std::string(payload), event->retain};
            taskENTER_CRITICAL(&g_update_lock);
            std::swap(g_update_request, request);
            g_update_requested = true;
            taskEXIT_CRITICAL(&g_update_lock);
        } else if (g_subscribe_config && topic == g_config_set_topic && !payload.empty()) {
            ConfigRequest request{std::string(payload), event->retain};
            taskENTER_CRITICAL(&g_config_request_lock);
            std::swap(g_config_request, request);
            g_config_requested = true;
            taskEXIT_CRITICAL(&g_config_request_lock);
        } else if (g_subscribe_config && topic == g_rails_set_topic && !payload.empty()) {
            RailsRequest request{std::string(payload), event->retain};
            taskENTER_CRITICAL(&g_rails_request_lock);
            std::swap(g_rails_request, request);
            g_rails_requested = true;
            taskEXIT_CRITICAL(&g_rails_request_lock);
        } else if (g_subscribe_config && topic == g_led_set_topic && !payload.empty()) {
            LedRequest request{std::string(payload), event->retain};
            taskENTER_CRITICAL(&g_led_request_lock);
            std::swap(g_led_request, request);
            g_led_requested = true;
            taskEXIT_CRITICAL(&g_led_request_lock);
        } else if (topic == g_log_level_topic) {
            if (const auto level = diagnostics::parse_level_name(payload)) {
                g_log_level_request = static_cast<int>(*level);
            } else {
                ESP_LOGW(kTag, "unknown log level \"%.*s\" (none, error, warn, info, debug)",
                         static_cast<int>(payload.size()), payload.data());
            }
        }
        break;
    }
    case MQTT_EVENT_ERROR:
        // Once per outage, not for every attempt after it.
        if (!g_outage_logged.exchange(true)) {
            ESP_LOGW(kTag, "connection error (broker %s:%u); retrying in the background", g_settings.host.c_str(),
                     g_settings.port);
        }
        break;
    default:
        break;
    }
}

}  // namespace

MqttSettings default_settings()
{
    MqttSettings s;
    s.host.set(CONFIG_CLIMASENSE_MQTT_HOST);
    s.port = static_cast<uint16_t>(CONFIG_CLIMASENSE_MQTT_PORT);
    s.username.set(CONFIG_CLIMASENSE_MQTT_USERNAME);
    s.password.set(CONFIG_CLIMASENSE_MQTT_PASSWORD);
    s.base_topic.set(CONFIG_CLIMASENSE_MQTT_BASE_TOPIC);
#ifdef CONFIG_CLIMASENSE_MQTT_HA_DISCOVERY
    s.ha_discovery = true;
#endif
    s.ha_prefix.set(CONFIG_CLIMASENSE_MQTT_HA_PREFIX);
    s.publish_interval_s = static_cast<uint16_t>(CONFIG_CLIMASENSE_MQTT_PUBLISH_INTERVAL);
    return s;
}

esp_err_t start(const MqttSettings &settings, const Identity &identity, bool subscribe_config)
{
    if (const auto problem = validate(settings)) {
        ESP_LOGE(kTag, "MQTT settings not usable: %s", to_string(*problem));
        return ESP_ERR_INVALID_ARG;
    }
    if (!mqtt_configured(settings)) {
        ESP_LOGW(kTag, "no broker configured; values are not sent");
        return ESP_OK;
    }
    ESP_RETURN_ON_FALSE(g_client == nullptr, ESP_ERR_INVALID_STATE, kTag, "already started");
    g_settings = settings;
    g_identity = identity;
    g_state_topic = state_topic(g_settings.base_topic.view(), g_identity.device_id);
    g_diag_topic = diag_topic(g_settings.base_topic.view(), g_identity.device_id);
    g_status_topic = status_topic(g_settings.base_topic.view(), g_identity.device_id);
    g_ha_status_topic = ha_status_topic(g_settings.ha_prefix.view());
    g_boot_topic = boot_topic(g_settings.base_topic.view(), g_identity.device_id);
    g_log_topic = log_topic(g_settings.base_topic.view(), g_identity.device_id);
    g_ble_topic = ble_topic(g_settings.base_topic.view(), g_identity.device_id);
    g_presence_topic = presence_topic(g_settings.base_topic.view(), g_identity.device_id);
    g_log_level_topic = log_level_topic(g_settings.base_topic.view(), g_identity.device_id);
    g_update_topic = update_topic(g_settings.base_topic.view(), g_identity.device_id);
    g_update_status_topic = update_status_topic(g_settings.base_topic.view(), g_identity.device_id);
    g_config_topic = config_topic(g_settings.base_topic.view(), g_identity.device_id);
    g_config_set_topic = config_set_topic(g_settings.base_topic.view(), g_identity.device_id);
    g_config_result_topic = config_result_topic(g_settings.base_topic.view(), g_identity.device_id);
    g_rails_set_topic = rails_set_topic(g_settings.base_topic.view(), g_identity.device_id);
    g_rails_topic = rails_topic(g_settings.base_topic.view(), g_identity.device_id);
    g_led_set_topic = led_set_topic(g_settings.base_topic.view(), g_identity.device_id);
    g_led_topic = led_topic(g_settings.base_topic.view(), g_identity.device_id);
    g_subscribe_config = subscribe_config;

    esp_mqtt_client_config_t config{};
    config.broker.address.hostname = g_settings.host.c_str();
    config.broker.address.port = g_settings.port;
    config.broker.address.transport = MQTT_TRANSPORT_OVER_TCP;  // plain, decided 2026-11-20
    config.credentials.client_id = g_identity.device_id.c_str();
    if (!g_settings.username.empty()) {
        config.credentials.username = g_settings.username.c_str();
        if (!g_settings.password.empty()) {
            config.credentials.authentication.password = g_settings.password.c_str();
        }
    }
    config.session.last_will.topic = g_status_topic.c_str();
    config.session.last_will.msg = kOffline.data();
    config.session.last_will.msg_len = static_cast<int>(kOffline.size());
    config.session.last_will.qos = 1;
    config.session.last_will.retain = 1;
    config.session.keepalive = kKeepaliveS;
    config.buffer.size = 4096;  // the boot report carries up to 2 KB of log

    g_client = esp_mqtt_client_init(&config);
    ESP_RETURN_ON_FALSE(g_client != nullptr, ESP_FAIL, kTag, "client init");
    ESP_RETURN_ON_ERROR(esp_mqtt_client_register_event(g_client, MQTT_EVENT_ANY, on_event, nullptr), kTag, "events");
    ESP_RETURN_ON_ERROR(esp_mqtt_client_start(g_client), kTag, "client start");
    ESP_LOGI(kTag, "publishing to %s%s every %u s (broker %s:%u%s)", g_diag_topic.c_str(),
             g_settings.state_message ? " and .../state" : ", state message off",
             static_cast<unsigned>(g_settings.publish_interval_s), g_settings.host.c_str(), g_settings.port,
             g_settings.ha_discovery ? ", Home Assistant discovery on" : "");
    return ESP_OK;
}

bool connected() { return g_connected; }

uint32_t connection_losses() { return g_connection_losses; }

void set_boot_report(std::string json)
{
    const std::lock_guard<std::mutex> lock(g_boot_lock);
    g_boot_report = std::move(json);
}

void confirm_boot_report()
{
    const std::lock_guard<std::mutex> lock(g_boot_lock);
    if (g_boot_report.empty()) {
        return;
    }
    g_boot_report = boot_json_confirmed(g_boot_report);
    // Delivered again like the first report: now if connected, else on the next connection. The
    // crash summary, if any, is still in it, so waiting for this one to erase the dump is right.
    g_boot_delivered = false;
    if (g_client != nullptr && g_connected) {
        g_boot_msg_id = esp_mqtt_client_enqueue(g_client, g_boot_topic.c_str(), g_boot_report.data(),
                                                static_cast<int>(g_boot_report.size()), 1, 1, true);
    }
}

bool boot_report_delivered() { return g_boot_delivered; }

bool publish_log(const std::string &json)
{
    if (!g_connected || g_client == nullptr) {
        return false;
    }
    return esp_mqtt_client_enqueue(g_client, g_log_topic.c_str(), json.data(), static_cast<int>(json.size()), 0, 0,
                                   true) >= 0;
}

bool publish_ble(const std::string &json)
{
    if (!g_connected || g_client == nullptr) {
        return false;
    }
    return esp_mqtt_client_enqueue(g_client, g_ble_topic.c_str(), json.data(), static_cast<int>(json.size()), 0, 0,
                                   true) >= 0;
}

bool publish_presence(const std::string &json)
{
    if (!g_connected || g_client == nullptr) {
        return false;
    }
    return esp_mqtt_client_enqueue(g_client, g_presence_topic.c_str(), json.data(), static_cast<int>(json.size()), 1,
                                   0, true) >= 0;
}

std::optional<UpdateRequest> take_update_request()
{
    UpdateRequest request;
    bool requested = false;
    taskENTER_CRITICAL(&g_update_lock);
    if (g_update_requested) {
        std::swap(request, g_update_request);  // moves only: no allocation inside the critical section
        g_update_requested = false;
        requested = true;
    }
    taskEXIT_CRITICAL(&g_update_lock);
    if (!requested) {
        return std::nullopt;
    }
    return request;
}

bool publish_update_status(const std::string &json)
{
    if (!g_connected || g_client == nullptr) {
        return false;
    }
    return esp_mqtt_client_enqueue(g_client, g_update_status_topic.c_str(), json.data(),
                                   static_cast<int>(json.size()), 1, 0, true) >= 0;
}

std::optional<ConfigRequest> take_config_request()
{
    ConfigRequest request;
    bool requested = false;
    taskENTER_CRITICAL(&g_config_request_lock);
    if (g_config_requested) {
        std::swap(request, g_config_request);  // moves only: no allocation inside the critical section
        g_config_requested = false;
        requested = true;
    }
    taskEXIT_CRITICAL(&g_config_request_lock);
    if (!requested) {
        return std::nullopt;
    }
    return request;
}

void set_config_report(std::string json)
{
    const std::lock_guard<std::mutex> lock(g_config_lock);
    g_config_report = std::move(json);
}

bool publish_config_result(const std::string &json)
{
    if (!g_connected || g_client == nullptr) {
        return false;
    }
    g_config_result_acked = false;
    g_config_result_msg_id = -1;
    const int id = esp_mqtt_client_enqueue(g_client, g_config_result_topic.c_str(), json.data(),
                                           static_cast<int>(json.size()), 1, 0, true);
    g_config_result_msg_id = id;
    if (id > 0 && g_other_ack_id == id) {
        g_config_result_acked = true;  // the ack came before the ID was stored
    }
    return id >= 0;
}

bool config_result_delivered() { return g_config_result_acked; }

std::optional<RailsRequest> take_rails_request()
{
    RailsRequest request;
    bool requested = false;
    taskENTER_CRITICAL(&g_rails_request_lock);
    if (g_rails_requested) {
        std::swap(request, g_rails_request);  // moves only: no allocation inside the critical section
        g_rails_requested = false;
        requested = true;
    }
    taskEXIT_CRITICAL(&g_rails_request_lock);
    if (!requested) {
        return std::nullopt;
    }
    return request;
}

bool publish_rails(const std::string &json)
{
    if (!g_connected || g_client == nullptr) {
        return false;
    }
    return esp_mqtt_client_enqueue(g_client, g_rails_topic.c_str(), json.data(), static_cast<int>(json.size()), 1, 0,
                                   true) >= 0;
}

std::optional<LedRequest> take_led_request()
{
    LedRequest request;
    bool requested = false;
    taskENTER_CRITICAL(&g_led_request_lock);
    if (g_led_requested) {
        std::swap(request, g_led_request);  // moves only: no allocation inside the critical section
        g_led_requested = false;
        requested = true;
    }
    taskEXIT_CRITICAL(&g_led_request_lock);
    if (!requested) {
        return std::nullopt;
    }
    return request;
}

bool publish_led(const std::string &json)
{
    if (!g_connected || g_client == nullptr) {
        return false;
    }
    return esp_mqtt_client_enqueue(g_client, g_led_topic.c_str(), json.data(), static_cast<int>(json.size()), 1, 0,
                                   true) >= 0;
}

std::optional<diagnostics::LogLevel> take_log_level_request()
{
    const int level = g_log_level_request.exchange(-1);
    if (level < 0) {
        return std::nullopt;
    }
    return static_cast<diagnostics::LogLevel>(level);
}

bool publish_state(const std::string &json)
{
    if (!g_connected || g_client == nullptr) {
        return false;
    }
    return esp_mqtt_client_enqueue(g_client, g_state_topic.c_str(), json.data(), static_cast<int>(json.size()), 1,
                                   0, true) >= 0;
}

bool publish_diag(const std::string &json)
{
    if (!g_connected || g_client == nullptr) {
        return false;
    }
    g_state_acked = false;
    g_state_msg_id = -1;
    // QoS 1: the broker's ack tells the status LED that the values arrived (decided 2026-11-22).
    const int id = esp_mqtt_client_enqueue(g_client, g_diag_topic.c_str(), json.data(),
                                           static_cast<int>(json.size()), 1, 0, true);
    g_state_msg_id = id;
    return id >= 0;
}

bool state_delivered()
{
    const int id = g_state_msg_id;
    return id > 0 && (g_state_acked || g_other_ack_id == id);
}

}  // namespace telemetry

#include "portal/portal.h"

#include <algorithm>
#include <array>
#include <atomic>
#include <cstdio>
#include <mutex>
#include <string>
#include <vector>

#include "esp_check.h"
#include "esp_http_server.h"
#include "esp_log.h"
#include "esp_system.h"
#include "esp_timer.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "lwip/sockets.h"
#include <unistd.h>

#include "board/board.h"
#include "net/wifi.h"
#include "portal/dns_answer.h"
#include "portal/form.h"
#include "ota/ota.h"
#include "portal/page.h"
#include "settings/store.h"
#include "telemetry/client.h"

namespace portal {

namespace {

constexpr const char *kTag = "portal";
constexpr uint64_t kRestartDelayUs = 2'000'000;  // lets the "saved" page reach the browser

std::mutex g_lock;              // open() and close() come from the main task and a timer
std::atomic<bool> g_open{false};
Context g_context;
std::vector<net::AccessPoint> g_networks;
std::array<uint8_t, 4> g_ip{};
char g_root_url[24] = {};

httpd_handle_t g_server = nullptr;
esp_timer_handle_t g_close_timer = nullptr;
esp_timer_handle_t g_restart_timer = nullptr;

// The latest status of an update started from a URL in the page ({"state":...}, ota/logic.h
// status_json), which the page's script asks for once a second.
std::mutex g_update_lock;
std::string g_update_status = "{\"state\":\"idle\"}";  // under g_update_lock

std::atomic<bool> g_dns_run{false};
std::atomic<bool> g_dns_alive{false};

// --- DNS ------------------------------------------------------------------------------------

void dns_task(void *)
{
    const int sock = socket(AF_INET, SOCK_DGRAM, IPPROTO_UDP);
    if (sock < 0) {
        ESP_LOGE(kTag, "DNS: no socket (errno %d)", errno);
        g_dns_alive = false;
        vTaskDelete(nullptr);
        return;
    }
    sockaddr_in addr{};
    addr.sin_family = AF_INET;
    addr.sin_port = htons(53);
    addr.sin_addr.s_addr = htonl(INADDR_ANY);
    timeval timeout{1, 0};  // wake up every second to see whether to stop
    setsockopt(sock, SOL_SOCKET, SO_RCVTIMEO, &timeout, sizeof(timeout));
    if (bind(sock, reinterpret_cast<sockaddr *>(&addr), sizeof(addr)) != 0) {
        ESP_LOGE(kTag, "DNS: cannot bind port 53 (errno %d)", errno);
        ::close(sock);  // the socket call, not portal::close()
        g_dns_alive = false;
        vTaskDelete(nullptr);
        return;
    }

    std::array<uint8_t, 512> rx{};
    std::array<uint8_t, 512> tx{};
    while (g_dns_run) {
        sockaddr_in from{};
        socklen_t from_len = sizeof(from);
        const int n = recvfrom(sock, rx.data(), rx.size(), 0, reinterpret_cast<sockaddr *>(&from), &from_len);
        if (n <= 0) {
            continue;  // timeout, or a broken packet
        }
        const auto length = build_dns_answer(std::span<const uint8_t>(rx.data(), static_cast<std::size_t>(n)), g_ip, tx);
        if (length) {
            sendto(sock, tx.data(), *length, 0, reinterpret_cast<sockaddr *>(&from), from_len);
        }
    }
    ::close(sock);  // the socket call, not portal::close()
    g_dns_alive = false;
    vTaskDelete(nullptr);
}

// --- HTTP -----------------------------------------------------------------------------------

esp_err_t send_page(httpd_req_t *req, const std::string &html)
{
    httpd_resp_set_type(req, "text/html; charset=utf-8");
    httpd_resp_set_hdr(req, "Cache-Control", "no-store");
    return httpd_resp_send(req, html.data(), static_cast<ssize_t>(html.size()));
}

PageModel base_model()
{
    PageModel m;
    m.device_id = net::device_id();
    m.firmware_version = g_context.firmware_version;
    m.build_id = g_context.build_id;
    m.board_revision = g_context.board_revision;
    m.cc = board::cc_diagnostics();
    m.previous_cc_withdrawal = board::previous_cc_withdrawal();
    m.wifi_connected = net::connected();
    m.net = &g_context.net;
    m.device = &g_context.device;
    m.mqtt = &g_context.mqtt;
    m.sensors = &g_context.sensors;
    m.mqtt_connected = g_context.mqtt_connected != nullptr && g_context.mqtt_connected();
    m.display = g_context.display_present != nullptr && g_context.display_present();
    m.display_failed = g_context.display_failed != nullptr && g_context.display_failed();
    m.panel_remembered = g_context.panel_remembered != nullptr && g_context.panel_remembered();
    m.light_sensor = g_context.light_sensor;
    m.microphone = g_context.microphone;
    m.radar = g_context.radar;
    m.input_current = g_context.input_current;
    m.setup_only = g_context.setup_only;
    if (m.setup_only) {
        m.notice = "Setup only: 1.5 A USB-C is not enough for a radar. With a radar, use 3 A USB-C or a "
                   "configured dedicated 5 V / 2 A USB-A charger. Without one, leave Radar installed "
                   "unticked under Device and save.";
    }
    m.pressure_sensor = g_context.pressure_sensor;
    m.sensor_latch = board::explain(board::sensor_latch());
    m.loads_left_out = board::loads_left_out();
    m.mqtt_password_stored = !g_context.mqtt.password.empty();
    m.password_stored = !g_context.net.password.empty();
    m.networks = g_networks;
    return m;
}

esp_err_t handle_root(httpd_req_t *req)
{
    return send_page(req, render_settings_page(base_model()));
}

// A rescan without the script: scan, then reload the page.
esp_err_t handle_scan(httpd_req_t *req)
{
    g_networks = net::scan();
    httpd_resp_set_status(req, "303 See Other");
    httpd_resp_set_hdr(req, "Location", "/");
    return httpd_resp_send(req, "Searching...", HTTPD_RESP_USE_STRLEN);
}

// A rescan from the page's script: only the selector's options, so what was typed stays.
esp_err_t handle_networks(httpd_req_t *req)
{
    g_networks = net::scan();
    return send_page(req, render_network_options(g_networks, g_context.net.ssid.view()));
}

void restart(void *)
{
    ESP_LOGI(kTag, "restarting with the new settings");
    esp_restart();
}

// Reads a form body of at most kMaxFormBytes. False when the request was answered already (too
// large) or the connection is gone; `result` is then what the handler returns.
bool read_form(httpd_req_t *req, std::string &body, esp_err_t &result)
{
    if (req->content_len > kMaxFormBytes) {
        result = httpd_resp_send_err(req, HTTPD_413_CONTENT_TOO_LARGE, "Form too large");
        return false;
    }
    body.assign(req->content_len, '\0');
    std::size_t received = 0;
    while (received < body.size()) {
        const int n = httpd_req_recv(req, body.data() + received, body.size() - received);
        if (n == HTTPD_SOCK_ERR_TIMEOUT) {
            continue;
        }
        if (n <= 0) {
            result = ESP_FAIL;  // connection gone; the server closes it
            return false;
        }
        received += static_cast<std::size_t>(n);
    }
    return true;
}

esp_err_t handle_save(httpd_req_t *req)
{
    std::string body;
    if (esp_err_t result = ESP_OK; !read_form(req, body, result)) {
        return result;
    }

    const FormResult result = apply_form(body, g_context.net, g_context.device, g_context.mqtt, g_context.sensors);
    if (!result.ok()) {
        PageModel m = base_model();
        m.net = &result.net;  // the user's input, so it need not be typed again
        m.device = &result.device;
        m.mqtt = &result.mqtt;
        m.sensors = &result.sensors;
        m.errors = result.errors;
        m.other_network = result.other_network;
        m.other_ssid = result.other_ssid;
        ESP_LOGI(kTag, "form not saved: %u problem(s)", static_cast<unsigned>(result.errors.size()));
        return send_page(req, render_settings_page(m));
    }

    const auto net_error = settings::save_net(*g_context.store, result.net);
    const auto device_error = settings::save_device(*g_context.store, result.device);
    const auto mqtt_error = settings::save_mqtt(*g_context.store, result.mqtt);
    const auto sensors_error = settings::save_sensors(*g_context.store, result.sensors);
    // What is stored: from here on the page shows it, also if something else or one of the steps below
    // fails, and saving again does not bring the old values back.
    if (!net_error) {
        g_context.net = result.net;
    }
    if (!device_error) {
        g_context.device = result.device;
    }
    if (!mqtt_error) {
        g_context.mqtt = result.mqtt;
    }
    if (!sensors_error) {
        g_context.sensors = result.sensors;
    }
    if (net_error || device_error || mqtt_error || sensors_error) {
        PageModel m = base_model();
        m.net = &result.net;
        m.device = &result.device;
        m.mqtt = &result.mqtt;
        m.sensors = &result.sensors;
        m.notice = "The settings could not be stored (storage error). Please try again.";
        ESP_LOGE(kTag, "storing the settings failed");
        return send_page(req, render_settings_page(m));
    }

    // Last, so that a page with errors never releases the supply.
    if (result.release_sensors && board::sensor_latch() != board::SensorLatch::None) {
        if (const esp_err_t err = board::clear_sensor_latch(); err != ESP_OK) {
            PageModel m = base_model();
            m.notice = "The settings are saved, but the sensor supply could not be released (storage error). "
                       "Please try again.";
            ESP_LOGE(kTag, "releasing the sensor supply failed: %s", esp_err_to_name(err));
            return send_page(req, render_settings_page(m));
        }
        ESP_LOGW(kTag, "sensor supply released in the setup page");
    }
    if (result.retry_loads) {
        if (const esp_err_t err = board::retry_loads(); err != ESP_OK) {
            PageModel m = base_model();
            m.notice = "The settings are saved, but trying everything again could not be noted (storage error). "
                       "Please try again.";
            ESP_LOGE(kTag, "trying all loads again not stored: %s", esp_err_to_name(err));
            return send_page(req, render_settings_page(m));
        }
        ESP_LOGW(kTag, "all loads are tried again after the restart");
    }
    if (result.forget_panel) {
        if (settings::save_panel_remembered(*g_context.store, false)) {
            PageModel m = base_model();
            m.notice = "The settings are saved, but the display panel could not be forgotten (storage error). "
                       "Please try again.";
            ESP_LOGE(kTag, "forgetting the display panel failed");
            return send_page(req, render_settings_page(m));
        }
        ESP_LOGW(kTag, "display panel forgotten in the setup page");
    }

    ESP_LOGI(kTag, "settings saved (network \"%s\")", result.net.ssid.c_str());
    const std::string_view name = settings::display_name(result.device, net::device_id());
    const esp_err_t sent = send_page(req, render_saved_page(name, result.net.ssid.view()));
    esp_timer_start_once(g_restart_timer, kRestartDelayUs);
    return sent;
}


esp_err_t send_text(httpd_req_t *req, const char *status, const std::string &text)
{
    httpd_resp_set_type(req, "text/plain; charset=utf-8");
    if (status != nullptr) {
        httpd_resp_set_status(req, status);
    }
    return httpd_resp_sendstr(req, text.c_str());
}

// Firmware upload: the raw image as the request body (sent by the page's script).
esp_err_t handle_update(httpd_req_t *req)
{
    if (g_context.setup_only) {
        return send_text(req, "409 Conflict", "Firmware updates require normal operation. Finish power setup first.");
    }
    char query[32] = {};
    char force_value[4] = {};
    const bool force = httpd_req_get_url_query_str(req, query, sizeof(query)) == ESP_OK &&
                       httpd_query_key_value(query, "force", force_value, sizeof(force_value)) == ESP_OK &&
                       force_value[0] == '1';
    httpd_resp_set_type(req, "text/plain; charset=utf-8");

    ota::Upload upload;
    if (upload.begin(force) != ESP_OK) {
        httpd_resp_set_status(req, "409 Conflict");
        return httpd_resp_sendstr(req, ("Not started: " + upload.error()).c_str());
    }
    std::array<uint8_t, 4096> chunk{};
    constexpr int kUploadTimeouts = 12;  // in a row, 5 s each (HTTPD_DEFAULT_CONFIG)
    int timeouts = 0;
    std::size_t remaining = req->content_len;
    while (remaining > 0) {
        const int n = httpd_req_recv(req, reinterpret_cast<char *>(chunk.data()), std::min(remaining, chunk.size()));
        // A phone that leaves the Wi-Fi closes nothing: without a limit the update would never end.
        if (n == HTTPD_SOCK_ERR_TIMEOUT && ++timeouts < kUploadTimeouts) {
            continue;
        }
        if (n <= 0) {
            upload.abort();
            return ESP_FAIL;  // connection gone
        }
        timeouts = 0;
        if (upload.write(std::span<const uint8_t>(chunk.data(), static_cast<std::size_t>(n))) != ESP_OK) {
            // Read nothing more; the browser gets the reason and the connection is closed.
            httpd_resp_set_status(req, "400 Bad Request");
            httpd_resp_set_hdr(req, "Connection", "close");
            return httpd_resp_sendstr(req, ("Not installed: " + upload.error()).c_str());
        }
        remaining -= static_cast<std::size_t>(n);
    }
    if (upload.finish() != ESP_OK) {
        httpd_resp_set_status(req, "400 Bad Request");
        return httpd_resp_sendstr(req, ("Not installed: " + upload.error()).c_str());
    }
    const std::string done = "Version " + upload.version() +
                             " installed. The device restarts and tries it; if it does not come up properly, it returns "
                             "to the previous version by itself.";
    const esp_err_t sent = httpd_resp_sendstr(req, done.c_str());
    esp_timer_start_once(g_restart_timer, kRestartDelayUs);
    return sent;
}

// Where the update task reports: kept for the page, and sent to the broker as an MQTT update
// would be (dropped there when no broker is connected).
bool report_url_update(const std::string &json)
{
    {
        const std::lock_guard<std::mutex> lock(g_update_lock);
        g_update_status = json;
    }
    telemetry::publish_update_status(json);
    return true;
}

// Firmware update from a URL: the device downloads it itself, over its own Wi-Fi connection,
// while the portal stays open; the page then asks /update_status for the progress.
esp_err_t handle_update_url(httpd_req_t *req)
{
    if (g_context.setup_only) {
        return send_text(req, "409 Conflict", "Firmware updates require normal operation. Finish power setup first.");
    }
    std::string body;
    if (esp_err_t result = ESP_OK; !read_form(req, body, result)) {
        return result;
    }
    const UrlUpdate request = parse_url_update(body);
    if (!request.ok()) {
        return send_text(req, "400 Bad Request", request.error);
    }
    if (ota::unsigned_build()) {
        return send_text(req, "409 Conflict",
                         "This firmware is an unsigned local build: it cannot check an image's signature, so it "
                         "installs no update over the air. Update it over USB.");
    }
    // Checked here for a quick, clear answer; without it the download would fail only after its
    // 15 s timeout.
    if (!net::connected()) {
        return send_text(req, "409 Conflict",
                         "The device is not connected to Wi-Fi, so it cannot download. Save the Wi-Fi settings "
                         "first, or upload the file instead.");
    }
    if (ota::on_trial()) {
        return send_text(req, "409 Conflict",
                         "The running firmware is still on trial after an update; try again in a few minutes.");
    }
    if (ota::busy()) {
        return send_text(req, "409 Conflict", "An update is already running.");
    }
    {
        const std::lock_guard<std::mutex> lock(g_update_lock);
        g_update_status = "{\"state\":\"starting\"}";
    }
    ESP_LOGI(kTag, "update from a URL entered in the setup page%s", request.force ? " (forced)" : "");
    if (const esp_err_t err = ota::start_from_url({request.url, request.force}, report_url_update); err != ESP_OK) {
        return send_text(req, "409 Conflict", std::string("Not started: ") + esp_err_to_name(err));
    }
    return send_text(req, nullptr, "Started");
}

esp_err_t handle_update_status(httpd_req_t *req)
{
    std::string json;
    {
        const std::lock_guard<std::mutex> lock(g_update_lock);
        json = g_update_status;
    }
    httpd_resp_set_type(req, "application/json");
    httpd_resp_set_hdr(req, "Cache-Control", "no-store");
    return httpd_resp_sendstr(req, json.c_str());
}

// Anything else, including the addresses phones and laptops probe to detect a portal: a
// redirect to the page. With a body, which iOS needs to recognise the portal (as in ESP-IDF's
// captive portal example).
esp_err_t handle_other(httpd_req_t *req, httpd_err_code_t)
{
    httpd_resp_set_status(req, "303 See Other");
    httpd_resp_set_hdr(req, "Location", g_root_url);
    return httpd_resp_send(req, "Redirect to the ClimaSense setup", HTTPD_RESP_USE_STRLEN);
}

esp_err_t start_server()
{
    httpd_config_t config = HTTPD_DEFAULT_CONFIG();
    config.max_open_sockets = 7;    // phones open several at once while probing
    config.lru_purge_enable = true; // drop the oldest instead of refusing new ones
    config.stack_size = 8192;       // pages are built in the handler
    ESP_RETURN_ON_ERROR(httpd_start(&g_server, &config), kTag, "web server");

    static const httpd_uri_t root{.uri = "/", .method = HTTP_GET, .handler = handle_root, .user_ctx = nullptr};
    static const httpd_uri_t save{.uri = "/save", .method = HTTP_POST, .handler = handle_save, .user_ctx = nullptr};
    static const httpd_uri_t scan{.uri = "/scan", .method = HTTP_GET, .handler = handle_scan, .user_ctx = nullptr};
    static const httpd_uri_t networks{.uri = "/networks", .method = HTTP_GET, .handler = handle_networks, .user_ctx = nullptr};
    static const httpd_uri_t update{.uri = "/update", .method = HTTP_POST, .handler = handle_update, .user_ctx = nullptr};
    httpd_register_uri_handler(g_server, &root);
    httpd_register_uri_handler(g_server, &save);
    httpd_register_uri_handler(g_server, &scan);
    httpd_register_uri_handler(g_server, &networks);
    static const httpd_uri_t update_url{.uri = "/update_url", .method = HTTP_POST, .handler = handle_update_url,
                                        .user_ctx = nullptr};
    static const httpd_uri_t update_status{.uri = "/update_status", .method = HTTP_GET,
                                           .handler = handle_update_status, .user_ctx = nullptr};
    httpd_register_uri_handler(g_server, &update);
    httpd_register_uri_handler(g_server, &update_url);
    httpd_register_uri_handler(g_server, &update_status);
    httpd_register_err_handler(g_server, HTTPD_404_NOT_FOUND, handle_other);
    return ESP_OK;
}

void close_timer(void *) { close(); }

}  // namespace

// "climasense-a1b2c3" -> "ClimaSense-a1b2c3"
std::string access_point_name()
{
    std::string id = net::device_id();
    const std::size_t dash = id.find('-');
    return "ClimaSense" + (dash == std::string::npos ? std::string("-") + id : id.substr(dash));
}

esp_err_t open(const Context &context)
{
    std::lock_guard<std::mutex> lock(g_lock);
    if (g_close_timer == nullptr) {
        esp_timer_create_args_t args{};
        args.callback = close_timer;
        args.name = "portal_close";
        ESP_RETURN_ON_ERROR(esp_timer_create(&args, &g_close_timer), kTag, "close timer");
        args.callback = restart;
        args.name = "portal_restart";
        ESP_RETURN_ON_ERROR(esp_timer_create(&args, &g_restart_timer), kTag, "restart timer");
    }
    if (g_open) {
        esp_timer_stop(g_close_timer);
        esp_timer_start_once(g_close_timer, static_cast<uint64_t>(kOpenMinutes) * 60 * 1'000'000);
        ESP_LOGI(kTag, "setup stays open for another %u minutes", static_cast<unsigned>(kOpenMinutes));
        return ESP_OK;
    }
    ESP_RETURN_ON_FALSE(context.store != nullptr, ESP_ERR_INVALID_ARG, kTag, "no settings store");
    // Only once: saving updates this copy, and the caller's settings are those of the last start.
    if (g_context.store == nullptr) {
        g_context = context;
    }

    g_networks = net::scan();  // before the access point: the list is ready for the first page

    const std::string name = access_point_name();
    ESP_RETURN_ON_ERROR(net::start_access_point(name.c_str(), g_ip), kTag, "access point");
    snprintf(g_root_url, sizeof(g_root_url), "http://%u.%u.%u.%u/", g_ip[0], g_ip[1], g_ip[2], g_ip[3]);

    for (int i = 0; i < 30 && g_dns_alive; ++i) {
        vTaskDelay(pdMS_TO_TICKS(100));  // a DNS task from an earlier opening is still ending
    }
    g_dns_run = true;
    g_dns_alive = true;
    if (xTaskCreate(dns_task, "portal_dns", 4096, nullptr, 5, nullptr) != pdPASS) {
        g_dns_alive = false;
        g_dns_run = false;
        net::stop_access_point();
        return ESP_ERR_NO_MEM;
    }
    if (const esp_err_t err = start_server(); err != ESP_OK) {
        g_dns_run = false;
        net::stop_access_point();
        return err;
    }

    esp_timer_start_once(g_close_timer, static_cast<uint64_t>(kOpenMinutes) * 60 * 1'000'000);
    g_open = true;
    ESP_LOGW(kTag, "setup open for %u minutes: join the Wi-Fi network \"%s\" and open %s",
             static_cast<unsigned>(kOpenMinutes), name.c_str(), g_root_url);
    return ESP_OK;
}

void close()
{
    std::lock_guard<std::mutex> lock(g_lock);
    if (!g_open) {
        return;
    }
    g_open = false;
    esp_timer_stop(g_close_timer);
    if (g_server != nullptr) {
        httpd_stop(g_server);
        g_server = nullptr;
    }
    g_dns_run = false;  // the DNS task ends within a second
    net::stop_access_point();
    ESP_LOGI(kTag, "setup closed");
}

bool is_open() { return g_open; }

}  // namespace portal

#include "ota/ota.h"

#include <algorithm>
#include <array>
#include <atomic>
#include <cstring>
#include <mutex>

#include "esp_app_desc.h"
#include "esp_check.h"
#include "esp_crt_bundle.h"
#include "esp_http_client.h"
#include "esp_https_ota.h"
#include "esp_log.h"
#include "esp_ota_ops.h"
#include "esp_partition.h"
#include "esp_secure_boot.h"
#include "esp_system.h"
#include "esp_timer.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "nvs.h"
#include "sdkconfig.h"

#include "board/board.h"

namespace ota {

namespace {

constexpr const char *kTag = "ota";
constexpr const char *kNvsNamespace = "ota";
constexpr const char *kFailedKey = "failed";
constexpr const char *kUnsignedReason =
    "this firmware is unsigned (a local build) and cannot check an image's signature; update it over USB";

std::atomic<bool> g_busy{false};
// The running firmware carries no signature, so it has no key to check an image against: every
// update would fail, but only after the whole download. Set once in init().
std::atomic<bool> g_unsigned{false};
UpdateCommand g_command;
StatusFn g_status = nullptr;
std::string g_floor;     // set once at start, before any update can begin
uint32_t g_board = 0;    // the same; 0: not known

std::mutex g_failed_lock;
std::string g_failed;  // the version that failed its trial on this board (logic.h), under g_failed_lock

std::string failed_version()
{
    const std::lock_guard<std::mutex> lock(g_failed_lock);
    return g_failed;
}

// Remembers `version` as the one that failed its trial (empty: none), in NVS if it changed.
void remember_failed(const std::string &version)
{
    {
        const std::lock_guard<std::mutex> lock(g_failed_lock);
        if (version == g_failed) {
            return;
        }
        g_failed = version;
    }
    nvs_handle_t nvs = 0;
    esp_err_t err = nvs_open(kNvsNamespace, NVS_READWRITE, &nvs);
    if (err == ESP_OK) {
        err = version.empty() ? nvs_erase_key(nvs, kFailedKey) : nvs_set_str(nvs, kFailedKey, version.c_str());
        if (err == ESP_ERR_NVS_NOT_FOUND) {
            err = ESP_OK;  // nothing to erase
        }
        if (err == ESP_OK) {
            err = nvs_commit(nvs);
        }
        nvs_close(nvs);
    }
    if (err != ESP_OK) {
        ESP_LOGE(kTag, "failed version not stored: %s", esp_err_to_name(err));  // kept until restart
    } else if (version.empty()) {
        ESP_LOGI(kTag, "no version remembered as failed any more");
    } else {
        ESP_LOGW(kTag, "version %s failed its trial; commands for it are refused unless forced", version.c_str());
    }
}

void report(std::string_view state, std::optional<int> progress = std::nullopt, std::string_view detail = {})
{
    if (g_status != nullptr) {
        g_status(status_json(state, progress, detail));
    }
}

// Ends an update that does not lead to a restart.
void idle()
{
    board::pause_radar_supply(board::RadarPause::Update, false);
    g_busy = false;
}

const char *running_version() { return esp_app_get_description()->version; }
const char *running_project() { return esp_app_get_description()->project_name; }

// The start of the image being downloaded, read back from the free slot: esp_https_ota shows only
// the app description, which ends before the board marker.
std::optional<Fit> downloaded_fit()
{
    std::array<uint8_t, kImageHeadBytes> head{};
    const esp_partition_t *partition = esp_ota_get_next_update_partition(nullptr);
    if (partition == nullptr || esp_partition_read(partition, 0, head.data(), head.size()) != ESP_OK) {
        return std::nullopt;
    }
    return image_fit(head, running_project(), g_board);
}

std::string describe(esp_err_t err)
{
    if (err == ESP_ERR_OTA_VALIDATE_FAILED) {
        return "image check failed (not signed with our key, or damaged)";
    }
    return esp_err_to_name(err);
}

void restart_soon()
{
    vTaskDelay(pdMS_TO_TICKS(2000));  // lets the last status message and the page reach their way
    esp_restart();
}

void update_task(void *)
{
    // Not a warning: a retained command comes at every reconnect, and warnings go out over MQTT.
    ESP_LOGI(kTag, "update command: %s%s", g_command.url.c_str(),
             g_command.force ? " (forced)" : (g_command.force_ignored ? " (\"force\" ignored: retained)" : ""));
    report("starting", std::nullopt, g_command.url);

    esp_http_client_config_t http{};
    http.url = g_command.url.c_str();
    http.timeout_ms = 15000;
    http.keep_alive_enable = true;
    // HTTPS servers are checked against ESP-IDF's bundle of the common root certificates, so a
    // release can be fetched straight from GitHub. The image's signature is checked either way.
    http.crt_bundle_attach = esp_crt_bundle_attach;
    // GitHub answers a release download with a redirect to its storage server, whose address was
    // 927 characters long on 2026-11-30. The request line for it has to fit the send buffer
    // (default 512 bytes); the receive buffer is raised with it for the long header.
    http.buffer_size = 4096;
    http.buffer_size_tx = 4096;
    esp_https_ota_config_t config{};
    config.http_config = &http;

    esp_https_ota_handle_t handle = nullptr;
    esp_err_t err = esp_https_ota_begin(&config, &handle);
    if (err != ESP_OK) {
        ESP_LOGE(kTag, "update not started: %s", describe(err).c_str());
        report("failed", std::nullopt, "download: " + describe(err));
        idle();
        vTaskDelete(nullptr);
        return;
    }

    esp_app_desc_t desc{};
    if (esp_https_ota_get_img_desc(handle, &desc) != ESP_OK) {
        esp_https_ota_abort(handle);
        report("failed", std::nullopt, "not a firmware image");
        idle();
        vTaskDelete(nullptr);
        return;
    }
    // Decided on the image's header alone: nothing has been written to flash yet, and the abort
    // closes the download.
    if (std::string_view(desc.project_name, strnlen(desc.project_name, sizeof(desc.project_name))) !=
        running_project()) {
        esp_https_ota_abort(handle);
        ESP_LOGW(kTag, "update refused: %s", fit_reason(Fit::OtherProject).data());
        report("refused", std::nullopt, fit_reason(Fit::OtherProject));
        idle();
        vTaskDelete(nullptr);
        return;
    }
    const Decision decision = decide(running_version(), desc.version, g_command.force, g_floor, failed_version());
    if (decision != Decision::Install) {
        esp_https_ota_abort(handle);
        const std::string detail =
            decision_detail(decision, running_version(), desc.version, g_floor,
                            g_command.force_ignored ? "\"force\" counts only in a command that is not retained"
                                                    : "add \"force\" to install it anyway");
        if (decision == Decision::Current) {
            ESP_LOGI(kTag, "version %s is running already; nothing to install", desc.version);
            report("current", std::nullopt, detail);
        } else {
            ESP_LOGW(kTag, "update refused: %s", detail.c_str());
            report("refused", std::nullopt, detail);
        }
        idle();
        vTaskDelete(nullptr);
        return;
    }
    ESP_LOGW(kTag, "installing version %s from %s%s", desc.version, g_command.url.c_str(),
             g_command.force ? " (forced)" : "");
    report("downloading", 0, desc.version);

    board::pause_radar_supply(board::RadarPause::Update, true);  // from here on the flash is erased
    int last_reported = 0;
    bool fit_checked = false;
    constexpr int64_t kNoProgressUs = 60'000'000;
    int last_read = 0;
    int64_t progress_at = esp_timer_get_time();
    do {
        err = esp_https_ota_perform(handle);
        // The first pass writes the image's first 1024 bytes: enough to see which boards it is for,
        // before the rest is downloaded. Nothing boots from the slot until the update is finished.
        if (!fit_checked && err == ESP_ERR_HTTPS_OTA_IN_PROGRESS &&
            esp_https_ota_get_image_len_read(handle) >= static_cast<int>(kImageHeadBytes)) {
            fit_checked = true;
            const auto fit = downloaded_fit();
            if (fit != Fit::Fits) {
                esp_https_ota_abort(handle);
                const std::string_view why = fit ? fit_reason(*fit) : "the image's start could not be read back";
                ESP_LOGW(kTag, "update refused: %.*s", static_cast<int>(why.size()), why.data());
                report(fit ? "refused" : "failed", std::nullopt, why);
                idle();
                vTaskDelete(nullptr);
                return;
            }
        }
        const int size = esp_https_ota_get_image_size(handle);
        const int read = esp_https_ota_get_image_len_read(handle);
        // A server that stays connected and sends nothing counts as "in progress" for ever.
        if (read != last_read) {
            last_read = read;
            progress_at = esp_timer_get_time();
        } else if (err == ESP_ERR_HTTPS_OTA_IN_PROGRESS && esp_timer_get_time() - progress_at > kNoProgressUs) {
            err = ESP_ERR_TIMEOUT;
        }
        if (size > 0) {
            const int percent = static_cast<int>(static_cast<int64_t>(read) * 100 / size);
            if (percent >= last_reported + 10) {
                last_reported = percent - percent % 10;
                report("downloading", last_reported);
            }
        }
    } while (err == ESP_ERR_HTTPS_OTA_IN_PROGRESS);

    if (err == ESP_OK && (!fit_checked || !esp_https_ota_is_complete_data_received(handle))) {
        err = ESP_ERR_INVALID_SIZE;
    }
    if (err != ESP_OK) {
        esp_https_ota_abort(handle);
        ESP_LOGE(kTag, "download failed: %s", describe(err).c_str());
        report("failed", std::nullopt, "download: " + describe(err));
        idle();
        vTaskDelete(nullptr);
        return;
    }
    err = esp_https_ota_finish(handle);  // checks the image, including its signature
    if (err != ESP_OK) {
        ESP_LOGE(kTag, "image not installed: %s", describe(err).c_str());
        report("failed", std::nullopt, describe(err));
        idle();
        vTaskDelete(nullptr);
        return;
    }
    remember_failed(failed_after_install(failed_version(), desc.version));
    ESP_LOGW(kTag, "version %s installed; restarting to try it", desc.version);
    report("restarting", 100, desc.version);
    restart_soon();
}

}  // namespace

esp_err_t start_from_url(const UpdateCommand &command, StatusFn status)
{
    if (g_unsigned) {  // not even forced: it could never succeed
        if (status != nullptr) {
            status(status_json("refused", std::nullopt, kUnsignedReason));
        }
        return ESP_ERR_NOT_SUPPORTED;
    }
    if (on_trial()) {
        if (status != nullptr) {
            status(status_json("refused", std::nullopt, "the running firmware is still on trial"));
        }
        return ESP_ERR_INVALID_STATE;
    }
    if (g_busy.exchange(true)) {
        if (status != nullptr) {
            status(status_json("refused", std::nullopt, "an update is already running"));
        }
        return ESP_ERR_INVALID_STATE;
    }
    g_command = command;
    g_status = status;
    if (xTaskCreate(update_task, "ota", 8192, nullptr, 3, nullptr) != pdPASS) {
        idle();
        return ESP_ERR_NO_MEM;
    }
    return ESP_OK;
}

bool busy() { return g_busy; }

bool unsigned_build() { return g_unsigned; }

void set_version_floor(std::string_view floor)
{
    g_floor = std::string(floor);
    if (!g_floor.empty()) {
        ESP_LOGI(kTag, "this board takes no firmware older than %s", g_floor.c_str());
    }
}

void set_board(uint32_t board, const BoardMarker &marker)
{
    g_board = board;
    const auto expected = reinterpret_cast<uintptr_t>(esp_app_get_description()) + sizeof(esp_app_desc_t);
    if (reinterpret_cast<uintptr_t>(&marker) != expected) {
        ESP_LOGE(kTag, "the board marker is not behind the app description: other boards cannot see which this is for");
    }
}

void init()
{
#if CONFIG_SECURE_SIGNED_APPS_RSA_SCHEME || CONFIG_SECURE_SIGNED_APPS_ECDSA_V2_SCHEME
    // The test ESP-IDF itself makes when it checks an update (signed apps without Secure Boot):
    // the key comes from the running firmware's signature block. Only release builds have one.
    // Its own error line for a missing signature is muted: it would go out over MQTT at every start.
    constexpr const char *kSecureBootTag = "secure_boot_v2";
    const esp_log_level_t level = esp_log_level_get(kSecureBootTag);
    esp_log_level_set(kSecureBootTag, ESP_LOG_NONE);
    esp_image_sig_public_key_digests_t digests{};
    const esp_err_t signature = esp_secure_boot_get_signature_blocks_for_running_app(false, &digests);
    esp_log_level_set(kSecureBootTag, level);
    g_unsigned = signature == ESP_ERR_NOT_FOUND;
    if (g_unsigned) {
        ESP_LOGW(kTag, "unsigned build: updates over the air are refused; update it over USB");
    } else if (signature != ESP_OK) {
        // Not known: updates go ahead, and the check at the end of the download decides.
        ESP_LOGE(kTag, "signature of the running firmware not readable: %s", esp_err_to_name(signature));
    }
#endif

    std::string stored;
    nvs_handle_t nvs = 0;
    if (nvs_open(kNvsNamespace, NVS_READONLY, &nvs) == ESP_OK) {  // not found until first written
        char text[sizeof(esp_app_desc_t::version) + 1]{};
        std::size_t length = sizeof(text);
        if (nvs_get_str(nvs, kFailedKey, text, &length) == ESP_OK) {
            stored = text;
        }
        nvs_close(nvs);
    }
    {
        const std::lock_guard<std::mutex> lock(g_failed_lock);
        g_failed = stored;
    }
    // The slot the board returned from: marked invalid by reject(), or aborted by the bootloader
    // after a restart on trial (a crash). It keeps that state until the next update writes there.
    std::string returned_from;
    if (const esp_partition_t *invalid = esp_ota_get_last_invalid_partition()) {
        esp_app_desc_t desc{};
        if (esp_ota_get_partition_description(invalid, &desc) == ESP_OK) {
            returned_from = desc.version;
        }
    }
    remember_failed(failed_at_start(stored, returned_from, running_version(), on_trial()));
    if (const std::string failed = failed_version(); !failed.empty() && failed == stored) {
        ESP_LOGI(kTag, "version %s failed its trial here; refused unless forced", failed.c_str());
    }
}

// --- Upload ------------------------------------------------------------------------------------

esp_err_t Upload::fail(esp_err_t err, std::string why)
{
    error_ = std::move(why);
    abort();
    return err;
}

esp_err_t Upload::begin(bool force)
{
    if (g_unsigned) {
        error_ = kUnsignedReason;
        return ESP_ERR_NOT_SUPPORTED;
    }
    if (on_trial()) {
        error_ = "the running firmware is still on trial; try again in a few minutes";
        return ESP_ERR_INVALID_STATE;
    }
    if (g_busy.exchange(true)) {
        error_ = "an update is already running";
        return ESP_ERR_INVALID_STATE;
    }
    const esp_partition_t *partition = esp_ota_get_next_update_partition(nullptr);
    if (partition == nullptr) {
        idle();
        error_ = "no update slot";
        return ESP_ERR_NOT_FOUND;
    }
    board::pause_radar_supply(board::RadarPause::Update, true);
    esp_ota_handle_t handle = 0;
    if (const esp_err_t err = esp_ota_begin(partition, OTA_WITH_SEQUENTIAL_WRITES, &handle); err != ESP_OK) {
        idle();
        error_ = esp_err_to_name(err);
        return err;
    }
    handle_ = handle;
    partition_ = partition;
    open_ = true;
    force_ = force;
    version_checked_ = false;
    head_length_ = 0;
    error_.clear();
    version_.clear();
    ESP_LOGW(kTag, "upload started%s", force ? " (older versions allowed)" : "");
    return ESP_OK;
}

esp_err_t Upload::write(std::span<const uint8_t> data)
{
    if (!open_) {
        return ESP_ERR_INVALID_STATE;
    }
    if (!version_checked_) {
        // Collect the start of the image, check its version, then write what was collected.
        const std::size_t take = std::min(data.size(), head_.size() - head_length_);
        std::copy_n(data.begin(), take, head_.begin() + static_cast<std::ptrdiff_t>(head_length_));
        head_length_ += take;
        data = data.subspan(take);
        if (head_length_ < head_.size()) {
            return ESP_OK;
        }
        const auto version = image_version(head_);
        if (!version) {
            return fail(ESP_ERR_INVALID_ARG, "this is not a ClimaSense firmware image (.bin)");
        }
        if (const auto fit = image_fit(head_, running_project(), g_board); fit && *fit != Fit::Fits) {
            return fail(ESP_ERR_INVALID_ARG, std::string(fit_reason(*fit)));
        }
        const Decision decision = decide(running_version(), *version, force_, g_floor, failed_version());
        if (decision == Decision::Current) {
            return fail(ESP_ERR_INVALID_VERSION, "version " + *version +
                                                     " is running already; tick \"Install anyway\" to install it again");
        }
        if (decision != Decision::Install) {
            return fail(ESP_ERR_INVALID_VERSION, decision_detail(decision, running_version(), *version, g_floor,
                                                                 "tick \"Install anyway\" to install it"));
        }
        version_ = *version;
        version_checked_ = true;
        if (const esp_err_t err = esp_ota_write(handle_, head_.data(), head_.size()); err != ESP_OK) {
            return fail(err, std::string("writing failed: ") + esp_err_to_name(err));
        }
    }
    if (!data.empty()) {
        if (const esp_err_t err = esp_ota_write(handle_, data.data(), data.size()); err != ESP_OK) {
            return fail(err, std::string("writing failed: ") + esp_err_to_name(err));
        }
    }
    return ESP_OK;
}

esp_err_t Upload::finish()
{
    if (!open_ || !version_checked_) {
        return fail(ESP_ERR_INVALID_SIZE, "the upload ended too early");
    }
    open_ = false;
    if (const esp_err_t err = esp_ota_end(handle_); err != ESP_OK) {  // checks image and signature
        idle();
        error_ = describe(err);
        return err;
    }
    const auto *partition = static_cast<const esp_partition_t *>(partition_);
    if (const esp_err_t err = esp_ota_set_boot_partition(partition); err != ESP_OK) {
        idle();
        error_ = esp_err_to_name(err);
        return err;
    }
    remember_failed(failed_after_install(failed_version(), version_));
    ESP_LOGW(kTag, "version %s uploaded and installed", version_.c_str());
    return ESP_OK;  // stays busy: the caller restarts
}

void Upload::abort()
{
    if (open_) {
        esp_ota_abort(handle_);
        open_ = false;
    }
    idle();
}

// --- Trial ---------------------------------------------------------------------------------------

bool on_trial()
{
    esp_ota_img_states_t state{};
    const esp_partition_t *running = esp_ota_get_running_partition();
    return running != nullptr && esp_ota_get_state_partition(running, &state) == ESP_OK &&
           state == ESP_OTA_IMG_PENDING_VERIFY;
}

namespace {

// The supervisor is the only writer of the boot verdict. Consume each
// report once so a stalled application cannot supply health indefinitely.
std::atomic<bool> g_healthy{false};
std::atomic<bool> g_confirmed{false};

uint32_t uptime_s()
{
    return static_cast<uint32_t>(esp_timer_get_time() / 1'000'000);
}

void trial_task(void *)
{
    for (;;) {
        const auto now = uptime_s();
        const auto verdict = TrialGuard{}.check(now, g_healthy.exchange(false));
        if (verdict == TrialGuard::Verdict::Reject) {
            // Never enable a load to recover a failed boot. Successful rollback
            // restarts here. Don't force a reset loop if no valid slot exists.
            const esp_err_t err = esp_ota_mark_app_invalid_rollback_and_reboot();
            ESP_LOGE(kTag, "rollback failed: %s; check the recovery image over USB", esp_err_to_name(err));
            vTaskDelay(pdMS_TO_TICKS(30'000));
            continue;
        }
        if (verdict == TrialGuard::Verdict::Accept) {
            const esp_err_t err = esp_ota_mark_app_valid_cancel_rollback();
            if (err == ESP_OK) {
                remember_failed(failed_after_confirm());
                ESP_LOGI(kTag, "firmware %s confirmed after its trial", running_version());
                g_confirmed = true;
                break;
            }
            ESP_LOGE(kTag, "confirmation failed: %s", esp_err_to_name(err));
        }
        vTaskDelay(pdMS_TO_TICKS(1000));
    }
    vTaskDelete(nullptr);
}

}  // namespace

esp_err_t supervise_trial()
{
    if (!on_trial()) {
        return ESP_OK;
    }
    // Match the OTA worker's flash-operation stack. No task on ordinary boots.
    return xTaskCreate(trial_task, "ota_trial", 8192, nullptr, 3, nullptr) == pdPASS ? ESP_OK : ESP_ERR_NO_MEM;
}

bool report_trial_health(bool healthy)
{
    g_healthy = healthy && uptime_s() >= TrialGuard::kMinTrialS;
    return g_confirmed.load();
}

}  // namespace ota

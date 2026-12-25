#include "radar/radar.h"

#include <algorithm>
#include <array>
#include <atomic>
#include <mutex>

#include "driver/uart.h"
#include "esp_check.h"
#include "esp_log.h"
#include "esp_timer.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"

#include "board/board.h"

namespace radar {

namespace {

constexpr const char *kTag = "radar";
constexpr uart_port_t kUart = UART_NUM_1;  // board.cpp connects the pins to it
constexpr uint32_t kStackBytes = 4096;
constexpr UBaseType_t kPriority = 2;  // below the sensor task's 5
constexpr int64_t kAckMs = 1'000;
constexpr int kTries = 2;

std::atomic<bool> g_started{false};
std::mutex g_lock;
Reading g_reading;  // under g_lock

// The task's own.
Parser g_parser;
Tracker g_tracker;
std::optional<Ack> g_ack;

int64_t now_ms() { return esp_timer_get_time() / 1000; }

// UART1 without pins: uart_set_pin() would reserve and drive them. The board connects them, and only
// while they may be (board::listen_radar, board::drive_radar_tx).
esp_err_t install_uart()
{
    uart_config_t cfg{};
    cfg.baud_rate = 115200;
    cfg.data_bits = UART_DATA_8_BITS;
    cfg.parity = UART_PARITY_DISABLE;
    cfg.stop_bits = UART_STOP_BITS_1;
    cfg.flow_ctrl = UART_HW_FLOWCTRL_DISABLE;
    cfg.source_clk = UART_SCLK_DEFAULT;
    ESP_RETURN_ON_ERROR(uart_driver_install(kUart, 1024, 0, 0, nullptr, 0), kTag, "UART driver");
    if (const esp_err_t err = uart_param_config(kUart, &cfg); err != ESP_OK) {
        (void)uart_driver_delete(kUart);
        return err;
    }
    return ESP_OK;
}

// Reads what arrives within `wait_ms`, or 32 bytes.
void pump(uint32_t wait_ms)
{
    std::array<uint8_t, 32> bytes;
    const int n = uart_read_bytes(kUart, bytes.data(), bytes.size(), pdMS_TO_TICKS(wait_ms));
    if (n < 0) {
        vTaskDelay(pdMS_TO_TICKS(wait_ms));  // cannot happen with the driver installed; never spin
        return;
    }
    for (int i = 0; i < n; ++i) {
        if (const auto frame = g_parser.feed(bytes[static_cast<std::size_t>(i)])) {
            if (frame->report) {
                g_tracker.feed(*frame->report, now_ms());
            }
            if (frame->ack) {
                g_ack = frame->ack;
            }
        }
    }
}

// Sends a command and waits for its answer. True if the module did it.
bool send(uint16_t word, std::optional<uint16_t> value = std::nullopt)
{
    g_ack.reset();
    const CommandFrame frame = command_frame(word, value);
    if (uart_write_bytes(kUart, frame.bytes.data(), frame.size) != static_cast<int>(frame.size)) {
        return false;
    }
    const int64_t end = now_ms() + kAckMs;
    while (now_ms() < end) {
        pump(20);
        if (g_ack && g_ack->command == word) {
            return g_ack->status == 0;
        }
    }
    return false;
}

// The LD2412 comes with its Bluetooth on, open to anybody with Hi-Link's app. The module stores the
// setting and cannot be asked for it, so this runs at every start. Our transmit line is driven only here.
bool switch_bluetooth_off()
{
    if (const esp_err_t err = board::drive_radar_tx(true); err != ESP_OK) {
        ESP_LOGW(kTag, "transmit line not connected: %s", esp_err_to_name(err));
        return false;
    }
    vTaskDelay(pdMS_TO_TICKS(20));  // the line idles high before the first start bit
    bool done = false;
    for (int i = 0; i < kTries && !done; ++i) {
        done = send(command::kEnableConfig, 1) && send(command::kBluetooth, 0) && send(command::kRestart);
    }
    if (!done) {
        (void)send(command::kEndConfig);  // or it would stay in its configuration mode without reports
    }
    if (const esp_err_t err = board::drive_radar_tx(false); err != ESP_OK) {
        ESP_LOGE(kTag, "transmit line not released: %s", esp_err_to_name(err));
    }
    return done;
}

void task(void *)
{
    Search search;
    std::optional<bool> bluetooth_off;
    int64_t bluetooth_at = 0;  // the next attempt
    int bluetooth_failures = 0;
    for (;;) {
        pump(100);
        const Module found = g_tracker.module();
        const bool paused = board::radar_supply_paused();
        if (paused) {
            search.wait(now_ms());
        }
        switch (paused ? Search::Step::None : search.tick(now_ms(), board::sensor_rail_on(), found)) {
        case Search::Step::SupplyOn:
            ESP_LOGI(kTag, "no LD2410S; looking for an LD2412 with its 5 V on");
            if (board::set_radar_supply(true) != ESP_OK) {
                search.give_up();
            }
            break;
        case Search::Step::SupplyOff:
            if (const esp_err_t err = board::set_radar_supply(false); err != ESP_OK) {
                ESP_LOGE(kTag, "5 V not switched off: %s", esp_err_to_name(err));
            }
            if (found == Module::None) {
                ESP_LOGW(kTag, "no radar module found although \"Radar installed\" is ticked");
            }
            break;
        case Search::Step::None:
            break;
        }
        const bool supplied = found == Module::Ld2410s ? board::sensor_rail_on() : board::radar_supply_on();
        if (found != Module::None) {
            g_tracker.set_supply(supplied);
        }
        // Every time: a supply that went off and on again has taken the line's pull-up away. Refused
        // after the heater cut-off, which has taken the line itself.
        (void)board::listen_radar(supplied || search.searching(),
                                  found == Module::Ld2410s  ? board::RadarFeed::SensorSupply
                                  : found == Module::Ld2412 ? board::RadarFeed::FiveVolts
                                                            : board::RadarFeed::Unknown);
        if (found == Module::Ld2412 && !bluetooth_off && supplied && now_ms() >= bluetooth_at) {
            ESP_LOGI(kTag, "LD2412 found");
            if (switch_bluetooth_off()) {
                bluetooth_off = true;
                ESP_LOGI(kTag, "LD2412: Bluetooth switched off, module restarting");
            } else if (++bluetooth_failures < 2) {
                bluetooth_at = now_ms() + 10'000;  // its 5 V may just have been paused
            } else {
                bluetooth_off = false;
                ESP_LOGW(kTag, "LD2412: Bluetooth not switched off, no answer to the commands");
            }
        }
        Reading now = g_tracker.reading(now_ms(), search.searching());
        now.bluetooth_off = bluetooth_off;
        const std::lock_guard lock(g_lock);
        if (now.module != g_reading.module || now.state != g_reading.state) {
            ESP_LOGI(kTag, "module %s, %s", to_string(now.module), to_string(now.state));
        }
        g_reading = now;
    }
}

}  // namespace

esp_err_t start()
{
    ESP_RETURN_ON_FALSE(!g_started, ESP_ERR_INVALID_STATE, kTag, "already started");
    ESP_RETURN_ON_ERROR(install_uart(), kTag, "UART");
    esp_err_t err = board::listen_radar(true, board::RadarFeed::Unknown);
    if (err == ESP_OK) {
        (void)uart_flush_input(kUart);  // what the change of the line's level looked like
        err = xTaskCreate(task, "radar", kStackBytes, nullptr, kPriority, nullptr) == pdPASS ? ESP_OK : ESP_ERR_NO_MEM;
    }
    if (err != ESP_OK) {
        (void)uart_driver_delete(kUart);
        return err;
    }
    g_started = true;
    return ESP_OK;
}

std::optional<Reading> reading()
{
    if (!g_started) {
        return std::nullopt;
    }
    const std::lock_guard lock(g_lock);
    return g_reading;
}

board::RadarWire wire_test()
{
    board::RadarWireLevels levels;
    if (g_started || board::probe_radar_wire(levels) != ESP_OK) {
        return board::RadarWire::NotRun;
    }
    const board::RadarWire wire = board::judge(levels);
    if (wire != board::RadarWire::Wired) {
        return wire;
    }
    // The levels follow. Now the serial port through the same wire, at the modules' speed.
    if (install_uart() != ESP_OK) {
        return board::RadarWire::NotRun;
    }
    constexpr std::array<uint8_t, 16> kPattern{0x55, 0xAA, 0x00, 0xFF, 0x01, 0x80, 0xFE, 0x7F,
                                               0x33, 0xCC, 0x0F, 0xF0, 0x12, 0x34, 0x56, 0x78};
    std::array<uint8_t, 16> back{};
    const bool connected = board::drive_radar_tx(true) == ESP_OK &&
                           board::listen_radar(true, board::RadarFeed::Unknown) == ESP_OK;
    if (connected) {
        vTaskDelay(pdMS_TO_TICKS(20));
        (void)uart_flush_input(kUart);
        (void)uart_write_bytes(kUart, kPattern.data(), kPattern.size());
        (void)uart_read_bytes(kUart, back.data(), back.size(), pdMS_TO_TICKS(50));
    }
    if (const esp_err_t err = board::drive_radar_tx(false); err != ESP_OK) {
        ESP_LOGE(kTag, "transmit line not released: %s", esp_err_to_name(err));
    }
    (void)board::listen_radar(false, board::RadarFeed::Unknown);
    (void)uart_driver_delete(kUart);
    if (!connected) {
        return board::RadarWire::NotRun;
    }
    return std::ranges::equal(back, kPattern) ? board::RadarWire::Wired : board::RadarWire::EchoFailed;
}

}  // namespace radar

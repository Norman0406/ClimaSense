#include "board/led.h"

#include <initializer_list>

#include "driver/gpio.h"
#include "driver/ledc.h"
#include "esp_check.h"

#include "board/board.h"

namespace board::led {

namespace {

constexpr const char *kTag = "led";

constexpr ledc_mode_t kMode = LEDC_LOW_SPEED_MODE;
constexpr ledc_timer_t kTimer = LEDC_TIMER_0;
constexpr uint32_t kFrequencyHz = 4000;
static_assert(kDutyMax == (1u << 10) - 1, "LEDC resolution must match kDutyMax");

struct Channel {
    gpio_num_t pin;
    ledc_channel_t channel;
};

// The pins come from the board's pin map (board::pins(), set by board::init()).
Channel g_red{GPIO_NUM_NC, LEDC_CHANNEL_0};
Channel g_green{GPIO_NUM_NC, LEDC_CHANNEL_1};
Channel g_blue{GPIO_NUM_NC, LEDC_CHANNEL_2};

esp_err_t config_channel(const Channel &ch)
{
    ledc_channel_config_t cfg{};
    cfg.gpio_num = ch.pin;
    cfg.speed_mode = kMode;
    cfg.channel = ch.channel;
    cfg.timer_sel = kTimer;
    cfg.duty = 0;
    cfg.hpoint = 0;
    // The LED is active low: inverting the output makes duty 0 = pin high = off.
    cfg.flags.output_invert = 1;
    return ledc_channel_config(&cfg);
}

esp_err_t set_channel(const Channel &ch, uint32_t duty)
{
    ESP_RETURN_ON_ERROR(ledc_set_duty(kMode, ch.channel, duty), kTag, "set duty");
    return ledc_update_duty(kMode, ch.channel);
}

}  // namespace

esp_err_t init()
{
    ledc_timer_config_t timer{};
    timer.speed_mode = kMode;
    timer.duty_resolution = LEDC_TIMER_10_BIT;
    timer.timer_num = kTimer;
    timer.freq_hz = kFrequencyHz;
    timer.clk_cfg = LEDC_AUTO_CLK;
    ESP_RETURN_ON_ERROR(ledc_timer_config(&timer), kTag, "timer");

    g_red.pin = static_cast<gpio_num_t>(pins().led_r);
    g_green.pin = static_cast<gpio_num_t>(pins().led_g);
    g_blue.pin = static_cast<gpio_num_t>(pins().led_b);

    for (const Channel &ch : {g_red, g_green, g_blue}) {
        ESP_RETURN_ON_ERROR(config_channel(ch), kTag, "channel IO%d", ch.pin);
    }
    return ESP_OK;
}

esp_err_t set(Rgb colour, uint8_t brightness)
{
    const Duty duty = to_duty(colour, brightness);
    ESP_RETURN_ON_ERROR(set_channel(g_red, duty.r), kTag, "red");
    ESP_RETURN_ON_ERROR(set_channel(g_green, duty.g), kTag, "green");
    return set_channel(g_blue, duty.b);
}

esp_err_t set_full(Rgb colour)
{
    const Duty duty{colour.r != 0 ? kDutyMax : 0, colour.g != 0 ? kDutyMax : 0, colour.b != 0 ? kDutyMax : 0};
    ESP_RETURN_ON_ERROR(set_channel(g_red, duty.r), kTag, "red");
    ESP_RETURN_ON_ERROR(set_channel(g_green, duty.g), kTag, "green");
    return set_channel(g_blue, duty.b);
}

}  // namespace board::led

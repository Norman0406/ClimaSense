// What the board component remembers in flash about its supplies: NVS namespace "supply", apart from
// the settings, so that saving or resetting settings does not touch it. Internal to the component.
#pragma once

#include <cstddef>
#include <cstdint>

#include "esp_err.h"

namespace board::supply_store {

// ESP_ERR_NVS_NOT_FOUND if the value was never written.
esp_err_t read(const char *key, uint8_t &value);
esp_err_t write(const char *key, uint8_t value);

}  // namespace board::supply_store

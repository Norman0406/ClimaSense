#include "supply_store.h"

#include "nvs.h"

namespace board::supply_store {

namespace {

constexpr const char *kNamespace = "supply";

// Opens the namespace, runs `use` on it and closes it again.
template <typename Use>
esp_err_t with_store(nvs_open_mode_t mode, Use use)
{
    nvs_handle_t handle{};
    esp_err_t err = nvs_open(kNamespace, mode, &handle);
    if (err == ESP_OK) {
        err = use(handle);
        nvs_close(handle);
    }
    return err;
}

}  // namespace

esp_err_t read(const char *key, uint8_t &value)
{
    // Read only: a namespace never written is "not found", also when there is no room to create it.
    return with_store(NVS_READONLY, [&](nvs_handle_t handle) { return nvs_get_u8(handle, key, &value); });
}

esp_err_t write(const char *key, uint8_t value)
{
    return with_store(NVS_READWRITE, [&](nvs_handle_t handle) {
        const esp_err_t err = nvs_set_u8(handle, key, value);
        return err == ESP_OK ? nvs_commit(handle) : err;
    });
}

}  // namespace board::supply_store

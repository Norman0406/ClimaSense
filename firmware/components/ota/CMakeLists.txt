idf_component_register(
    SRCS
        "src/logic.cpp"
        "src/ota.cpp"
    INCLUDE_DIRS "include"
    PRIV_REQUIRES board esp_timer app_update bootloader_support esp_app_format esp_http_client esp_https_ota esp_partition mbedtls nvs_flash
)

idf_component_register(
    SRCS
        "src/board.cpp"
        "src/button.cpp"
        "src/button_logic.cpp"
        "src/led.cpp"
        "src/led_logic.cpp"
        "src/revision.cpp"
        "src/source_current.cpp"
        "src/status_pattern.cpp"
    INCLUDE_DIRS "include"
    REQUIRES esp_driver_gpio
    PRIV_REQUIRES nvs_flash esp_driver_usb_serial_jtag esp_adc esp_driver_ledc esp_timer freertos
)

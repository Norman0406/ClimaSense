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
    PRIV_REQUIRES esp_driver_gptimer nvs_flash esp_driver_usb_serial_jtag esp_adc esp_driver_ledc esp_timer freertos
)

# IDF 6.1.1 calls these from separate translation units. Recheck the
# linked panic and restart paths whenever changing the toolchain or IDF.
if(CONFIG_CLIMASENSE_PANEL_QUALIFICATION)
    target_link_options(${COMPONENT_LIB} INTERFACE
        "-Wl,--wrap=esp_panic_handler_increment_entry_count"
        "-Wl,--wrap=esp_restart_noos")
endif()

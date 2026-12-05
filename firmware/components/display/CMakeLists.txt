idf_component_register(
    SRCS
        "src/canvas.cpp"
        "src/display.cpp"
        "src/esp_panel_bus.cpp"
        "src/font.cpp"
        "src/fonts.cpp"
        "src/screen.cpp"
        "src/ssd1680.cpp"
    INCLUDE_DIRS "include"
    REQUIRES sensors
    PRIV_REQUIRES board esp_driver_gpio esp_driver_spi esp_timer
)

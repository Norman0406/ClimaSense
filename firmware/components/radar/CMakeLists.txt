idf_component_register(
    SRCS
        "src/protocol.cpp"
        "src/radar.cpp"
        "src/tracker.cpp"
    INCLUDE_DIRS "include"
    REQUIRES board
    PRIV_REQUIRES esp_driver_uart esp_timer
)

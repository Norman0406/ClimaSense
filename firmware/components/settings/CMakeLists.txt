idf_component_register(
    SRCS
        "src/device.cpp"
        "src/led_command.cpp"
        "src/nvs_store.cpp"
        "src/rail_command.cpp"
        "src/remote_config.cpp"
        "src/store.cpp"
    INCLUDE_DIRS "include"
    REQUIRES board net nvs_flash sensors telemetry
)

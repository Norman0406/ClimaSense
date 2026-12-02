idf_component_register(
    SRCS
        "src/device.cpp"
        "src/nvs_store.cpp"
        "src/remote_config.cpp"
        "src/store.cpp"
    INCLUDE_DIRS "include"
    REQUIRES net nvs_flash sensors telemetry
)

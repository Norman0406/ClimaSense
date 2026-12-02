idf_component_register(
    SRCS "src/crash_cause.cpp" "src/diagnostics.cpp" "src/log_line.cpp"
    INCLUDE_DIRS "include"
    PRIV_REQUIRES esp_app_format espcoredump log
)

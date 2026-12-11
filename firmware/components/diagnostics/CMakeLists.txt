idf_component_register(
    SRCS "src/crash_cause.cpp" "src/diagnostics.cpp" "src/log_line.cpp" "src/system_sample.cpp"
         "src/system_stats.cpp"
    INCLUDE_DIRS "include"
    PRIV_REQUIRES esp_app_format espcoredump heap log
)

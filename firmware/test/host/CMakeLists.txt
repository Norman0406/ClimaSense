# Unit tests for the hardware-independent firmware logic, built with the PC's own compiler
# (not ESP-IDF) and GoogleTest. See firmware/README.md, "Tests on the PC".
cmake_minimum_required(VERSION 3.22)
project(climasense_host_tests C CXX)

# C++23 for std::expected, as the firmware uses it.
set(CMAKE_CXX_STANDARD 23)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

include(FetchContent)
FetchContent_Declare(
    googletest
    URL https://github.com/google/googletest/archive/refs/tags/v1.18.0.tar.gz
    URL_HASH SHA256=6e3191c1455468b3fc35a417fb565c1c5071aee1b7e7f85e30cf48a98d37d8b5
    DOWNLOAD_EXTRACT_TIMESTAMP TRUE
)
set(INSTALL_GTEST OFF CACHE BOOL "" FORCE)
FetchContent_MakeAvailable(googletest)

set(FW ${CMAKE_CURRENT_SOURCE_DIR}/../..)

add_executable(host_tests
    test_ble.cpp
    test_board.cpp
    test_bmp58x.cpp
    test_bus_scan.cpp
    test_button_logic.cpp
    test_crash_cause.cpp
    test_diagnostics_mqtt.cpp
    test_display.cpp
    test_led_command.cpp
    test_led_logic.cpp
    test_log_ring.cpp
    test_net.cpp
    test_ota.cpp
    test_portal.cpp
    test_radar.cpp
    test_rail_command.cpp
    test_recovery.cpp
    test_remote_config.cpp
    test_scd41.cpp
    test_settings.cpp
    test_sgp41.cpp
    test_sht45.cpp
    test_single_shot.cpp
    test_sound.cpp
    test_adc_frame.cpp
    test_source_current.cpp
    test_supply_cutoff.cpp
    test_status_pattern.cpp
    test_system_stats.cpp
    test_telemetry.cpp
    test_usb_charger.cpp
    test_veml6031.cpp
    test_voc_baseline.cpp
    ${FW}/components/ble/src/fhn_frame.cpp
    ${FW}/components/ble/src/sightings.cpp
    ${FW}/components/board/src/button_logic.cpp
    ${FW}/components/board/src/led_logic.cpp
    ${FW}/components/board/src/revision.cpp
    ${FW}/components/board/src/source_current.cpp
    ${FW}/components/board/src/status_pattern.cpp
    ${FW}/components/diagnostics/src/crash_cause.cpp
    ${FW}/components/diagnostics/src/log_line.cpp
    ${FW}/components/diagnostics/src/system_stats.cpp
    ${FW}/components/display/src/canvas.cpp
    ${FW}/components/display/src/font.cpp
    ${FW}/components/display/src/fonts.cpp
    ${FW}/components/display/src/screen.cpp
    ${FW}/components/display/src/ssd1680.cpp
    ${FW}/components/net/src/settings.cpp
    ${FW}/components/ota/src/logic.cpp
    ${FW}/components/portal/src/dns_answer.cpp
    ${FW}/components/portal/src/form.cpp
    ${FW}/components/portal/src/page.cpp
    ${FW}/components/radar/src/protocol.cpp
    ${FW}/components/radar/src/tracker.cpp
    ${FW}/components/sensors/src/a_weighting.cpp
    ${FW}/components/sensors/src/bmp58x.cpp
    ${FW}/components/sensors/src/sound_level.cpp
    ${FW}/components/settings/src/device.cpp
    ${FW}/components/settings/src/led_command.cpp
    ${FW}/components/settings/src/rail_command.cpp
    ${FW}/components/settings/src/remote_config.cpp
    ${FW}/components/settings/src/store.cpp
    ${FW}/components/telemetry/src/mqtt_settings.cpp
    ${FW}/components/telemetry/src/payload.cpp
    ${FW}/components/sensors/src/bus_scan.cpp
    ${FW}/components/sensors/src/scd41.cpp
    ${FW}/components/sensors/src/sgp41.cpp
    ${FW}/components/sensors/vendor/gas_index_algorithm/sensirion_gas_index_algorithm.c
    ${FW}/components/sensors/src/sht45.cpp
    ${FW}/components/sensors/src/veml6031.cpp
    ${FW}/components/sensors/src/voc_baseline.cpp
)
target_include_directories(host_tests PRIVATE
    ${FW}/components/ble/include
    ${FW}/components/board/include
    ${FW}/components/diagnostics/include
    ${FW}/components/display/include
    ${FW}/components/net/include
    ${FW}/components/ota/include
    ${FW}/components/portal/include
    ${FW}/components/radar/include
    ${FW}/components/sensors/include
    ${FW}/components/sensors/vendor/gas_index_algorithm
    ${FW}/components/settings/include
    ${FW}/components/telemetry/include
)
# Our code with all warnings as errors; Sensirion's vendored C file as it is.
target_compile_options(host_tests PRIVATE "$<$<COMPILE_LANGUAGE:CXX>:-Wall;-Wextra;-Werror>")
target_compile_definitions(host_tests PRIVATE TEST_DATA_DIR="${CMAKE_CURRENT_SOURCE_DIR}/data")
target_link_libraries(host_tests PRIVATE GTest::gtest_main GTest::gmock)

# The display's screens as pictures (tools/screen_preview.cpp): built with the tests so that it
# keeps compiling, run by hand when a layout changes.
add_executable(screen_preview
    ${FW}/tools/screen_preview.cpp
    ${FW}/components/display/src/canvas.cpp
    ${FW}/components/display/src/font.cpp
    ${FW}/components/display/src/fonts.cpp
    ${FW}/components/display/src/screen.cpp
)
target_include_directories(screen_preview PRIVATE
    ${FW}/components/board/include
    ${FW}/components/display/include
    ${FW}/components/sensors/include
)
target_compile_options(screen_preview PRIVATE -Wall -Wextra -Werror)

enable_testing()
include(GoogleTest)
gtest_discover_tests(host_tests)

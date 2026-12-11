#include <cstdint>
#include <optional>
#include <string>
#include <string_view>

#include <gtest/gtest.h>

#include "diagnostics/system_stats.h"

using diagnostics::CpuLoad;
using diagnostics::SystemStats;

namespace {

std::string field_name(std::string_view task)
{
    const auto name = diagnostics::task_field_name(task);
    EXPECT_EQ(name.back(), '\0');
    return name.data();
}

}  // namespace

TEST(TaskFieldName, LowerCaseLettersDigitsAndUnderscores)
{
    EXPECT_EQ(field_name("main"), "main");
    EXPECT_EQ(field_name("IDLE"), "idle");
    EXPECT_EQ(field_name("Tmr Svc"), "tmr_svc");
    EXPECT_EQ(field_name("mqtt_task"), "mqtt_task");
    EXPECT_EQ(field_name("nimble_host"), "nimble_host");
    EXPECT_EQ(field_name("ipc0"), "ipc0");
    EXPECT_EQ(field_name("a-b.c\"d\\e"), "a_b_c_d_e");  // nothing that needs escaping in a JSON key
    EXPECT_EQ(field_name("K\xc3\xbc" "che"), "k__che");  // bytes outside ASCII too
}

TEST(TaskFieldName, CutToFreeRtosLengthAndNeverEmpty)
{
    EXPECT_EQ(field_name("abcdefghijklmnopqrst"), "abcdefghijklmno");  // 15 characters and the end mark
    EXPECT_EQ(field_name(""), "unnamed");
}

TEST(SystemStats, TasksAreKeptInOrder)
{
    SystemStats stats;
    EXPECT_EQ(stats.stack_min_free_bytes(), std::nullopt);
    EXPECT_TRUE(stats.add_task("main", 4312));
    EXPECT_TRUE(stats.add_task("sensors", 2100));
    EXPECT_TRUE(stats.add_task("IDLE", 772));
    ASSERT_EQ(stats.task_count, 3u);
    EXPECT_EQ(stats.tasks[0].name_view(), "main");
    EXPECT_EQ(stats.tasks[0].free_bytes, 4312u);
    EXPECT_EQ(stats.tasks[2].name_view(), "idle");
    EXPECT_EQ(stats.stack_min_free_bytes(), 772u);
}

TEST(SystemStats, TasksOfOneNameShareAnEntryWithTheSmallerValue)
{
    SystemStats stats;
    stats.add_task("httpd", 5000);
    stats.add_task("main", 4000);
    stats.add_task("httpd", 3000);
    stats.add_task("HTTPD", 3500);  // the same field name
    ASSERT_EQ(stats.task_count, 2u);
    EXPECT_EQ(stats.tasks[0].name_view(), "httpd");
    EXPECT_EQ(stats.tasks[0].free_bytes, 3000u);
    EXPECT_EQ(stats.stack_min_free_bytes(), 3000u);
}

TEST(SystemStats, AFullTableDropsFurtherNames)
{
    SystemStats stats;
    for (std::size_t i = 0; i < diagnostics::kMaxTasks; ++i) {
        EXPECT_TRUE(stats.add_task("task" + std::to_string(i), 1000 + static_cast<uint32_t>(i)));
    }
    EXPECT_FALSE(stats.add_task("one_more", 10));
    EXPECT_EQ(stats.task_count, diagnostics::kMaxTasks);
    EXPECT_EQ(stats.stack_min_free_bytes(), 1000u);
    EXPECT_TRUE(stats.add_task("task3", 500));  // a name it has is still brought up to date
    EXPECT_EQ(stats.stack_min_free_bytes(), 500u);
}

TEST(CpuLoad, FirstSampleHasNoLoad)
{
    CpuLoad load;
    EXPECT_EQ(load.sample(900'000, 1'000'000), std::nullopt);
}

TEST(CpuLoad, WhatTheIdleTaskDidNotGet)
{
    CpuLoad load;
    load.sample(0, 0);
    EXPECT_EQ(load.sample(14'500'000, 15'000'000), 33u);    // 0.5 s of 15 s busy: 3.3 %
    EXPECT_EQ(load.sample(29'500'000, 30'000'000), 0u);     // all idle
    EXPECT_EQ(load.sample(29'500'000, 45'000'000), 1000u);  // never idle
    EXPECT_EQ(load.sample(37'000'000, 60'000'000), 500u);
}

TEST(CpuLoad, RoundsToTheNearestTenthOfAPercent)
{
    CpuLoad load;
    load.sample(0, 0);
    EXPECT_EQ(load.sample(2, 3), 333u);  // 1 of 3 busy
    EXPECT_EQ(load.sample(3, 6), 667u);  // 2 of 3 busy
}

TEST(CpuLoad, CountersBeyond32Bits)
{
    CpuLoad load;
    const uint64_t start = 5'000'000'000ull;  // 83 minutes in microseconds: past 2^32
    load.sample(start, start);
    EXPECT_EQ(load.sample(start + 7'200'000'000ull, start + 8'000'000'000ull), 100u);
}

TEST(CpuLoad, NoTimePassedOrACounterRunningBackwardsGivesNothing)
{
    CpuLoad load;
    load.sample(100, 1000);
    EXPECT_EQ(load.sample(100, 1000), std::nullopt);  // no time passed
    EXPECT_EQ(load.sample(150, 2000), 950u);
    EXPECT_EQ(load.sample(100, 3000), std::nullopt);  // idle counter backwards
    EXPECT_EQ(load.sample(600, 4000), 500u);          // the next one starts from that sample
    EXPECT_EQ(load.sample(700, 3500), std::nullopt);  // total backwards
    EXPECT_EQ(load.sample(700, 4500), 1000u);
}

TEST(CpuLoad, IdleTimeIsLimitedToTheTimePassed)
{
    CpuLoad load;
    load.sample(0, 0);
    EXPECT_EQ(load.sample(1200, 1000), 0u);
}

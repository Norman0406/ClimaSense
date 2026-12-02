#include <cstdint>
#include <string_view>

#include <gtest/gtest.h>

#include "diagnostics/crash_cause.h"

using diagnostics::crash_cause_name;

TEST(CrashCause, StackGuardAsInRelease0_11_0)
{
    // Both boards' boot reports after 0.11.0: mcause 0x0000001b, reason "unknown".
    EXPECT_EQ(crash_cause_name(0x1b), "Stack protection fault (stack overflow)");
}

TEST(CrashCause, InterruptsTheChipPanicsOn)
{
    EXPECT_EQ(crash_cause_name(24), "Interrupt wdt timeout");
    EXPECT_EQ(crash_cause_name(25), "Cache error");
    EXPECT_EQ(crash_cause_name(26), "Memory protection fault");
    EXPECT_EQ(crash_cause_name(0x8000'001bu), "Stack protection fault (stack overflow)");  // interrupt bit
}

TEST(CrashCause, RiscVExceptions)
{
    EXPECT_EQ(crash_cause_name(0), "Instruction address misaligned");
    EXPECT_EQ(crash_cause_name(2), "Illegal instruction");
    EXPECT_EQ(crash_cause_name(5), "Load access fault");
    EXPECT_EQ(crash_cause_name(7), "Store access fault");
    EXPECT_EQ(crash_cause_name(11), "Environment call from M-mode");
    EXPECT_EQ(crash_cause_name(15), "Store page fault");
}

TEST(CrashCause, NothingForTheRest)
{
    for (const uint32_t mcause : {10u, 14u, 16u, 23u, 28u, 0xFFFF'FFFFu}) {
        EXPECT_TRUE(crash_cause_name(mcause).empty()) << mcause;
    }
}

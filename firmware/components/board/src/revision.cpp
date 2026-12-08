#include "board/revision.h"

namespace board {

Revision classify_board_id(bool high_with_pull_up, bool high_with_pull_down)
{
    if (high_with_pull_up && !high_with_pull_down) {
        return Revision::R1_0;  // IO2 follows the pull: nothing is connected to it
    }
    if (!high_with_pull_up && !high_with_pull_down) {
        return Revision::R2_0;  // held low against the pull-up: R22
    }
    return Revision::Unknown;
}

std::string_view to_string(Revision revision)
{
    switch (revision) {
    case Revision::R1_0:
        return "1.0";
    case Revision::R2_0:
        return "2.0";
    case Revision::Unknown:
        break;
    }
    return "unknown";
}

std::string_view min_firmware(Revision revision)
{
    switch (revision) {
    case Revision::R1_0:
        return {};
    case Revision::R2_0:
        return kFirstRevision2Firmware;
    case Revision::Unknown:
        break;
    }
    return kFirstRevisionAwareFirmware;
}

}  // namespace board

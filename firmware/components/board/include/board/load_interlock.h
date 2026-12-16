#pragma once

#include <atomic>

namespace board {

// One boot only. Blocking new enables still permits an orderly stop.
// A forced cutoff also cancels peripheral work, even if isolation needs retries.
class LoadInterlock {
public:
    void block()
    {
        State expected = State::Normal;
        state_.compare_exchange_strong(expected, State::Stopping);
    }
    void force() { state_ = State::Cutoff; }
    bool blocked() const { return state_.load() != State::Normal; }
    bool forced() const { return state_.load() == State::Cutoff; }

private:
    enum class State { Normal, Stopping, Cutoff };
    std::atomic<State> state_{State::Normal};
};

}  // namespace board

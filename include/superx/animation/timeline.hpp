#pragma once

#include <string>

namespace superx::animation {

struct PlaybackState {
    int currentFrame {0};
    int startFrame {0};
    int endFrame {240};
    bool looping {true};
};

class Timeline {
public:
    [[nodiscard]] PlaybackState defaultPlayback() const;
    [[nodiscard]] std::string describePlayback() const;
};

} // namespace superx::animation

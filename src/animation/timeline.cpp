#include "superx/animation/timeline.hpp"

namespace superx::animation {

PlaybackState Timeline::defaultPlayback() const {
    return PlaybackState {};
}

std::string Timeline::describePlayback() const {
    return "Timeline placeholder: keyframe tracks, play/pause, scrubbing, and looped playback controls.";
}

} // namespace superx::animation

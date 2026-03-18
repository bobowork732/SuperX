#pragma once

#include "superx/core/types.hpp"

#include <string>
#include <vector>

namespace superx::media {

struct ExportTarget {
    std::string name;
    Resolution resolution {};
    bool includeAudio {false};
};

struct PlaybackControlState {
    bool playbackEnabled {true};
    bool scrubbingEnabled {true};
    std::string audioIconAsset;
};

class ExportPipeline {
public:
    [[nodiscard]] std::vector<ExportTarget> supportedTargets() const;
    [[nodiscard]] std::string describeVideoExport() const;
    [[nodiscard]] PlaybackControlState playbackControls() const;
};

} // namespace superx::media

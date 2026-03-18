#pragma once

#include "superx/core/types.hpp"

#include <string>
#include <vector>

namespace superx::io::exporting {

enum class ExportKind {
    ImageSequence,
    Mp4Video,
    AudioMuxedVideo
};

struct ExportRequest {
    ExportKind kind {ExportKind::ImageSequence};
    Resolution resolution {1920, 1080};
    bool includeAudio {false};
    std::string destination;
};

class AssetExporter {
public:
    virtual ~AssetExporter() = default;
    [[nodiscard]] virtual std::string name() const = 0;
    [[nodiscard]] virtual std::string exportAsset(const ExportRequest& request) const = 0;
};

} // namespace superx::io::exporting

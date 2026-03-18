#include "superx/media/export_pipeline.hpp"

namespace superx::media {

std::vector<ExportTarget> ExportPipeline::supportedTargets() const {
    return {
        {"PreviewSequence", {1280, 720}, false},
        {"ReviewMovie", {1920, 1080}, true},
    };
}

std::string ExportPipeline::describeVideoExport() const {
    return "Media export placeholder: image sequences, encoded video, and optional audio mixdown output.";
}

PlaybackControlState ExportPipeline::playbackControls() const {
    return PlaybackControlState {true, true, "assets/audioicon.svg"};
}

} // namespace superx::media

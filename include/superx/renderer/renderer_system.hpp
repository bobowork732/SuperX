#pragma once

#include "superx/renderer/path_tracer.hpp"
#include "superx/renderer/realtime_renderer.hpp"

#include <string>

namespace superx::renderer {

class RendererSystem {
public:
    [[nodiscard]] std::string describePathTracer() const;
    [[nodiscard]] std::string describeRealtimeViewport() const;
    [[nodiscard]] RenderSettings defaultSettings() const;
    [[nodiscard]] ProgressiveFrame interactivePreviewFrame() const;
    [[nodiscard]] ProgressiveFrame finalFramePreview(int completedSamples) const;
    [[nodiscard]] std::string sampleSceneSummary() const;

private:
    RealtimeRenderer realtimeRenderer_ {};
    PathTracer pathTracer_ {};
};

} // namespace superx::renderer

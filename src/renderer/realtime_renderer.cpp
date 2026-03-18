#include "superx/renderer/realtime_renderer.hpp"

namespace superx::renderer {

std::string RealtimeRenderer::describe() const {
    return "Realtime renderer: interactive viewport shading, camera controls, overlays, and fast feedback for scene edits.";
}

ProgressiveFrame RealtimeRenderer::renderPreview(const RenderScene& scene, const RenderSettings& settings) const {
    return ProgressiveFrame {
        .resolution = settings.viewportResolution,
        .completion = 1.0F,
        .complete = true,
        .status = "Realtime preview ready for '" + scene.name + "' at viewport resolution.",
    };
}

} // namespace superx::renderer

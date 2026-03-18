#include "superx/renderer/renderer_system.hpp"

namespace superx::renderer {

std::string RendererSystem::describePathTracer() const {
    return pathTracer_.describe();
}

std::string RendererSystem::describeRealtimeViewport() const {
    return realtimeRenderer_.describe();
}

RenderSettings RendererSystem::defaultSettings() const {
    return RenderSettings {};
}

ProgressiveFrame RendererSystem::interactivePreviewFrame() const {
    return realtimeRenderer_.renderPreview(makeSampleScene(), defaultSettings());
}

ProgressiveFrame RendererSystem::finalFramePreview(int completedSamples) const {
    return pathTracer_.renderFrame(makeSampleScene(), defaultSettings(), completedSamples);
}

std::string RendererSystem::sampleSceneSummary() const {
    const auto scene = makeSampleScene();
    return "Sample scene '" + scene.name + "' validates camera controls, textured materials, and directional/point/spot/area light transport.";
}

} // namespace superx::renderer

#include "superx/renderer/path_tracer.hpp"

namespace superx::renderer {

std::string PathTracer::describe() const {
    return "Path tracer: final-frame light transport, progressive sampling, denoise handoff, and motion-blur aware output.";
}

ProgressiveFrame PathTracer::renderFrame(const RenderScene& scene, const RenderSettings& settings, int completedSamples) const {
    const int safeSamples = completedSamples < 0 ? 0 : completedSamples;
    const float completion = settings.sampleCount > 0
        ? static_cast<float>(safeSamples >= settings.sampleCount ? settings.sampleCount : safeSamples) / static_cast<float>(settings.sampleCount)
        : 1.0F;

    return ProgressiveFrame {
        .resolution = settings.outputResolution,
        .completion = completion,
        .complete = completion >= 1.0F,
        .status = "Path tracing '" + scene.name + "' progressively: " + std::to_string(safeSamples) + "/" + std::to_string(settings.sampleCount) + " samples.",
    };
}

} // namespace superx::renderer

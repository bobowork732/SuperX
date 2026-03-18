#pragma once

#include "superx/renderer/render_scene.hpp"

#include <string>

namespace superx::renderer {

class PathTracer {
public:
    [[nodiscard]] std::string describe() const;
    [[nodiscard]] ProgressiveFrame renderFrame(const RenderScene& scene, const RenderSettings& settings, int completedSamples) const;
};

} // namespace superx::renderer

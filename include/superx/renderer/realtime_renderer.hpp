#pragma once

#include "superx/renderer/render_scene.hpp"

#include <string>

namespace superx::renderer {

class RealtimeRenderer {
public:
    [[nodiscard]] std::string describe() const;
    [[nodiscard]] ProgressiveFrame renderPreview(const RenderScene& scene, const RenderSettings& settings) const;
};

} // namespace superx::renderer

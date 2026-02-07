#include "integrator.hh"

#include <algorithm>

namespace superx {

std::vector<float> Integrator::make_dummy_frame(const RenderConfig& config, float base) const {
    const int width = config.resolution_x * config.resolution_percentage / 100;
    const int height = config.resolution_y * config.resolution_percentage / 100;
    std::vector<float> frame(static_cast<size_t>(width * height * 4), 0.0f);
    for (size_t i = 0; i < frame.size(); i += 4) {
        frame[i + 0] = base;
        frame[i + 1] = std::min(1.0f, base + 0.1f);
        frame[i + 2] = std::min(1.0f, base + 0.2f);
        frame[i + 3] = 1.0f;
    }
    return frame;
}

IntegratorResult Integrator::path_trace(const RenderConfig& config, int frame_index) const {
    const float tone = 0.02f + static_cast<float>(frame_index % 20) * 0.01f;
    return {make_dummy_frame(config, tone), make_dummy_frame(config, tone * config.background_light_strength)};
}

IntegratorResult Integrator::ray_trace(const RenderConfig& config, int frame_index) const {
    const float tone = 0.15f + static_cast<float>(frame_index % 10) * 0.02f;
    return {make_dummy_frame(config, tone), make_dummy_frame(config, tone * config.background_light_strength)};
}

}  // namespace superx

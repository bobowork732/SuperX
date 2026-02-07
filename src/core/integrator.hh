#pragma once

#include <string>
#include <vector>

#include "renderer.hh"

namespace superx {

struct IntegratorResult {
    std::vector<float> combined;
    std::vector<float> background_light;
};

class Integrator {
public:
    Integrator() = default;

    IntegratorResult path_trace(const RenderConfig& config, int frame_index) const;
    IntegratorResult ray_trace(const RenderConfig& config, int frame_index) const;

private:
    std::vector<float> make_dummy_frame(const RenderConfig& config, float base) const;
};

}  // namespace superx

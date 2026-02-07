#pragma once

#include <array>
#include <string>

namespace superx {

enum class LightType { Point, Sun, Area, Spot };

struct Light {
    LightType type = LightType::Point;
    std::string unit = "Watts";
    std::array<float, 3> color{1.0f, 1.0f, 1.0f};
    float intensity = 10.0f;
    bool casts_shadows = true;
    float shadow_softness = 0.1f;
    std::string falloff = "InverseSquare";
};

}  // namespace superx

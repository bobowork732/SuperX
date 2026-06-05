#include "superx_lights.hh"

#include <algorithm>
#include <cmath>

namespace superx {

Vec3 superx_light_direction(const Light& light, const Vec3& point, float& out_distance) {
    if (light.type == LightType::Sun) {
        out_distance = 1.0e12f;
        return normalize(-1.0f * light.direction);
    }
    const Vec3 to_light = light.position - point;
    out_distance = std::max(length(to_light), 1.0e-4f);
    return to_light / out_distance;
}

float superx_light_weight(const Light& light, const Vec3& point, const Vec3& wi) {
    if (light.type == LightType::Sun) {
        return light.energy;
    }
    const float distance = std::max(length(light.position - point), 1.0e-4f);
    float weight = light.energy / std::max(distance * distance, 1.0e-4f);
    if (light.type == LightType::Area) {
        weight *= std::max(light.size * light.size_y, 1.0e-4f);
    }
    if (light.type == LightType::Spot) {
        const Vec3 from_light_to_point = -1.0f * wi;
        const float cos_angle = dot(normalize(light.direction), from_light_to_point);
        const float inner = std::cos(light.spot_angle * std::max(0.0f, 1.0f - light.spot_blend) * 0.5f);
        const float outer = std::cos(light.spot_angle * 0.5f);
        if (cos_angle <= outer) {
            return 0.0f;
        }
        if (cos_angle < inner) {
            weight *= (cos_angle - outer) / std::max(inner - outer, 1.0e-4f);
        }
    }
    return weight;
}

}  // namespace superx

#include "superx_bsdf.hh"

#include <cmath>

namespace superx {

Vec3 superx_material_base_color(const Material& material) {
    return material.base_color;
}

Vec3 superx_emission(const Material& material) {
    return material.emission_color * material.emission_strength;
}

Vec3 superx_cosine_sample_hemisphere(const Vec3& normal, float r1, float r2) {
    constexpr float kPi = 3.14159265358979323846f;
    const float phi = 2.0f * kPi * r1;
    const float radius = std::sqrt(r2);
    const float x = std::cos(phi) * radius;
    const float y = std::sin(phi) * radius;
    const float z = std::sqrt(std::max(0.0f, 1.0f - r2));

    const Vec3 up = std::abs(normal.z) < 0.999f ? Vec3{0.0f, 0.0f, 1.0f} : Vec3{1.0f, 0.0f, 0.0f};
    const Vec3 tangent = normalize(cross(up, normal));
    const Vec3 bitangent = normalize(cross(normal, tangent));
    return normalize(tangent * x + bitangent * y + normal * z);
}

}  // namespace superx

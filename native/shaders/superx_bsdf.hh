#pragma once

#include "superx_math.hh"
#include "superx_scene.hh"

namespace superx {

Vec3 superx_material_base_color(const Material& material);
Vec3 superx_emission(const Material& material);
Vec3 superx_cosine_sample_hemisphere(const Vec3& normal, float r1, float r2);

}  // namespace superx

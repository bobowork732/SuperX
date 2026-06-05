#pragma once

#include "superx_math.hh"
#include "superx_scene.hh"

namespace superx {

Vec3 superx_light_direction(const Light& light, const Vec3& point, float& out_distance);
float superx_light_weight(const Light& light, const Vec3& point, const Vec3& wi);

}  // namespace superx

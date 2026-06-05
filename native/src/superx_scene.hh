#pragma once

#include <cstdint>
#include <string>
#include <vector>

#include "superx_math.hh"

namespace superx {

struct Material {
    Vec3 base_color = {0.8f, 0.8f, 0.8f};
    float metallic = 0.0f;
    float roughness = 0.5f;
    float alpha = 1.0f;
    Vec3 emission_color = {0.0f, 0.0f, 0.0f};
    float emission_strength = 0.0f;
};

struct Triangle {
    Vec3 v0;
    Vec3 v1;
    Vec3 v2;
    Vec3 n0;
    Vec3 n1;
    Vec3 n2;
    float uv0[2] = {0.0f, 0.0f};
    float uv1[2] = {0.0f, 0.0f};
    float uv2[2] = {0.0f, 0.0f};
    int material_index = 0;
};

enum class LightType {
    Sun,
    Point,
    Spot,
    Area,
};

struct Light {
    LightType type = LightType::Point;
    Vec3 color = {1.0f, 1.0f, 1.0f};
    float energy = 10.0f;
    Vec3 position = {0.0f, 0.0f, 0.0f};
    Vec3 direction = {0.0f, 0.0f, -1.0f};
    float size = 1.0f;
    float size_y = 1.0f;
    float spot_angle = 0.78539816339f;
    float spot_blend = 0.15f;
};

struct Camera {
    Vec3 origin = {0.0f, 0.0f, 0.0f};
    Vec3 forward = {0.0f, 0.0f, -1.0f};
    Vec3 right = {1.0f, 0.0f, 0.0f};
    Vec3 up = {0.0f, 1.0f, 0.0f};
    float fov_y = 0.872664626f;
};

struct Scene {
    Camera camera;
    bool has_camera = false;
    Vec3 world_color = {0.02f, 0.025f, 0.03f};
    std::vector<Material> materials;
    std::vector<Triangle> triangles;
    std::vector<Light> lights;
};

bool parse_scene_blob(const char* bytes, std::size_t length, Scene& out_scene, std::string& out_error);

}  // namespace superx

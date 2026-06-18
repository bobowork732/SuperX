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
    float alpha_threshold = 0.01f;
    Vec3 emission_color = {0.0f, 0.0f, 0.0f};
    float emission_strength = 0.0f;
    float glow_radius = 3.0f;
    float transmission = 0.0f;
    float ior = 1.45f;
    float glass_roughness = 0.02f;
    Vec3 absorption_color = {1.0f, 1.0f, 1.0f};
    float absorption_distance = 5.0f;
    bool transparent_shadows = true;
    float sss_weight = 0.0f;
    float sss_scale = 1.0f;
    Vec3 sss_radius = {1.0f, 0.2f, 0.1f};
    Vec3 sss_color = {1.0f, 0.8f, 0.65f};
    float normal_strength = 1.0f;
    int base_color_texture = -1;
    int normal_texture = -1;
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
    Vec3 motion = {0.0f, 0.0f, 0.0f};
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
    int samples = 1;
    float softness = 1.0f;
    bool visible = true;
    bool diffuse = true;
    bool glossy = true;
};

struct Camera {
    Vec3 origin = {0.0f, 0.0f, 0.0f};
    Vec3 forward = {0.0f, 0.0f, -1.0f};
    Vec3 right = {1.0f, 0.0f, 0.0f};
    Vec3 up = {0.0f, 1.0f, 0.0f};
    float fov_y = 0.872664626f;
    float shift_x = 0.0f;
    float shift_y = 0.0f;
    float clip_start = 0.1f;
    float clip_end = 1000.0f;
    float aperture_radius = 0.0f;
    float focus_distance = 10.0f;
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

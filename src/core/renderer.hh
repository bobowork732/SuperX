#pragma once

#include <string>
#include <vector>

namespace superx {

struct RenderConfig {
    std::string device = "AUTO";
    std::string gpu_backend = "CUDA";
    int resolution_x = 1920;
    int resolution_y = 1080;
    int resolution_percentage = 100;
    int samples_per_pixel = 256;
    int max_bounces = 8;
    int min_bounces = 0;
    float clamp_direct = 0.0f;
    float clamp_indirect = 0.0f;
    int seed = 0;
    bool enable_motion_blur = false;
    float motion_blur_shutter = 0.5f;
    int motion_blur_samples = 3;
    bool enable_denoise = true;
    float denoiser_strength = 0.75f;
    bool enable_background_light_pass = true;
    float background_light_strength = 1.0f;
    bool enable_grease_pencil = true;
    std::string output_format = "PNG";
    int mp4_frame_rate = 30;
    std::string color_management = "Filmic";
};

struct RenderBuffers {
    std::vector<float> combined;
    std::vector<float> diffuse;
    std::vector<float> glossy;
    std::vector<float> transmission;
    std::vector<float> emission;
    std::vector<float> albedo;
    std::vector<float> normal;
    std::vector<float> depth;
    std::vector<float> motion;
    std::vector<float> background_light;
    std::vector<float> shadow;
};

class Renderer {
public:
    Renderer();
    ~Renderer();

    bool init(const RenderConfig& cfg);
    bool load_scene_bundle(const std::string& path);
    void render_frame(int frame_index);
    bool write_png(const std::string& output_path) const;
    bool write_mp4(const std::string& output_path) const;

private:
    RenderConfig config_;
    RenderBuffers buffers_;
    bool scene_loaded_ = false;
};

}  // namespace superx

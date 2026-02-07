#include "renderer.hh"

#include <fstream>
#include <iostream>

#include "integrator.hh"

namespace superx {

Renderer::Renderer() = default;
Renderer::~Renderer() = default;

bool Renderer::init(const RenderConfig& cfg) {
    config_ = cfg;
    if (config_.device == "GPU" &&
        (config_.gpu_backend != "CUDA" && config_.gpu_backend != "OPTIX" && config_.gpu_backend != "VULKAN" &&
         config_.gpu_backend != "METAL")) {
        std::cerr << "Unsupported GPU backend; falling back to CPU\n";
        config_.device = "CPU";
    }
    return true;
}

bool Renderer::load_scene_bundle(const std::string& path) {
    std::ifstream in(path);
    scene_loaded_ = static_cast<bool>(in);
    return scene_loaded_;
}

void Renderer::render_frame(int frame_index) {
    if (!scene_loaded_) {
        std::cerr << "Scene not loaded before render; continuing with empty scene\n";
    }

    Integrator integrator;
    const auto result = integrator.path_trace(config_, frame_index);
    buffers_.combined = result.combined;
    if (config_.enable_background_light_pass) {
        buffers_.background_light = result.background_light;
    }
}

bool Renderer::write_png(const std::string& output_path) const {
    std::ofstream out(output_path);
    if (!out) {
        return false;
    }
    out << "SuperX PNG stub\n";
    out << "Pixels: " << buffers_.combined.size() / 4 << "\n";
    return true;
}

bool Renderer::write_mp4(const std::string& output_path) const {
    std::ofstream out(output_path);
    if (!out) {
        return false;
    }
    out << "SuperX MP4 stub\n";
    out << "FrameRate: " << config_.mp4_frame_rate << "\n";
    return true;
}

}  // namespace superx

#pragma once

#include <atomic>
#include <string>
#include <vector>

#include "superx_c_api.h"
#include "superx_scene.hh"

namespace superx {

class Context {
public:
    int set_device(int device, int device_index);
    int upload_scene(const char* blob, std::size_t size);
    int begin_frame(int frame_index, const SxRenderSettings& settings);
    int render_samples(int sample_count);
    int progress(SxProgress& out_progress) const;
    int end_frame();
    int render_frame(int frame_index, const SxRenderSettings& settings);
    int copy_framebuffer(float* out_rgba, std::size_t max_float_count) const;
    int copy_aux_buffer(int buffer_type, float* out_values, std::size_t max_float_count) const;
    int device_info(char* out_json, std::size_t max_bytes) const;
    void cancel();
    const char* stats() const;

private:
    Scene scene_;
    int device_ = SX_DEVICE_CPU;
    int device_index_ = 0;
    std::vector<float> framebuffer_;
    std::vector<float> accum_;
    std::vector<float> albedo_;
    std::vector<float> normal_;
    std::vector<float> depth_;
    SxRenderSettings active_settings_{};
    int active_frame_ = 0;
    int current_sample_ = 0;
    mutable std::string stats_ = "SuperX v0.3 ready";
    std::atomic<bool> cancelled_{false};
};

int render_cpu(const Scene& scene, const SxRenderSettings& settings, std::atomic<bool>& cancelled, std::vector<float>& framebuffer, std::string& stats);
int render_cuda(const Scene& scene, const SxRenderSettings& settings, std::atomic<bool>& cancelled, std::vector<float>& framebuffer, std::string& stats);

}  // namespace superx

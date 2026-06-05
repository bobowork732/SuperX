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
    int render_frame(int frame_index, const SxRenderSettings& settings);
    int copy_framebuffer(float* out_rgba, std::size_t max_float_count) const;
    void cancel();
    const char* stats() const;

private:
    Scene scene_;
    int device_ = SX_DEVICE_CPU;
    int device_index_ = 0;
    std::vector<float> framebuffer_;
    mutable std::string stats_ = "SuperX ready";
    std::atomic<bool> cancelled_{false};
};

int render_cpu(const Scene& scene, const SxRenderSettings& settings, std::atomic<bool>& cancelled, std::vector<float>& framebuffer, std::string& stats);
int render_cuda(const Scene& scene, const SxRenderSettings& settings, std::atomic<bool>& cancelled, std::vector<float>& framebuffer, std::string& stats);

}  // namespace superx

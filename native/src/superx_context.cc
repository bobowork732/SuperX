#include "superx_context.hh"

#include <algorithm>
#include <cstring>

namespace superx {

int Context::set_device(int device, int device_index) {
    if (device != SX_DEVICE_CPU && device != SX_DEVICE_CUDA) {
        stats_ = "unknown SuperX device";
        return -1;
    }
#if !defined(SUPERX_ENABLE_CUDA)
    if (device == SX_DEVICE_CUDA) {
        stats_ = "SuperX CUDA backend was not compiled";
        return -2;
    }
#endif
    device_ = device;
    device_index_ = device_index;
    (void)device_index_;
    return 0;
}

int Context::upload_scene(const char* blob, std::size_t size) {
    std::string error;
    if (!parse_scene_blob(blob, size, scene_, error)) {
        stats_ = error;
        return -1;
    }
    stats_ = "SuperX scene uploaded";
    return 0;
}

int Context::render_frame(int frame_index, const SxRenderSettings& settings) {
    (void)frame_index;
    cancelled_.store(false);
    if (device_ == SX_DEVICE_CUDA) {
        return render_cuda(scene_, settings, cancelled_, framebuffer_, stats_);
    }
    return render_cpu(scene_, settings, cancelled_, framebuffer_, stats_);
}

int Context::copy_framebuffer(float* out_rgba, std::size_t max_float_count) const {
    if (!out_rgba) {
        return -1;
    }
    if (max_float_count < framebuffer_.size()) {
        stats_ = "framebuffer destination is too small";
        return -2;
    }
    std::copy(framebuffer_.begin(), framebuffer_.end(), out_rgba);
    return 0;
}

void Context::cancel() {
    cancelled_.store(true);
}

const char* Context::stats() const {
    return stats_.c_str();
}

}  // namespace superx

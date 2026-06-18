#include "superx_context.hh"

#include <algorithm>
#include <cstdio>
#include <cstring>

namespace superx {

namespace {

void blend_frame(std::vector<float>& accum, const std::vector<float>& batch, int previous_samples, int batch_samples) {
    if (accum.empty()) {
        accum = batch;
        return;
    }
    const float total = static_cast<float>(std::max(previous_samples + batch_samples, 1));
    const float prev_weight = static_cast<float>(previous_samples) / total;
    const float batch_weight = static_cast<float>(batch_samples) / total;
    for (std::size_t i = 0; i < accum.size() && i < batch.size(); i += 4) {
        accum[i + 0] = accum[i + 0] * prev_weight + batch[i + 0] * batch_weight;
        accum[i + 1] = accum[i + 1] * prev_weight + batch[i + 1] * batch_weight;
        accum[i + 2] = accum[i + 2] * prev_weight + batch[i + 2] * batch_weight;
        accum[i + 3] = 1.0f;
    }
}

}  // namespace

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
    return 0;
}

int Context::upload_scene(const char* blob, std::size_t size) {
    std::string error;
    if (!parse_scene_blob(blob, size, scene_, error)) {
        stats_ = error;
        return -1;
    }
    stats_ = "SuperX v0.3 scene uploaded";
    return 0;
}

int Context::begin_frame(int frame_index, const SxRenderSettings& settings) {
    active_frame_ = frame_index;
    active_settings_ = settings;
    active_settings_.samples = std::max(settings.samples, 1);
    current_sample_ = 0;
    cancelled_.store(false);
    const std::size_t float_count = static_cast<std::size_t>(std::max(settings.width, 1)) * std::max(settings.height, 1) * 4;
    framebuffer_.assign(float_count, 0.0f);
    accum_.clear();
    albedo_.assign(float_count, 0.0f);
    normal_.assign(float_count, 0.0f);
    depth_.assign(static_cast<std::size_t>(std::max(settings.width, 1)) * std::max(settings.height, 1), 0.0f);
    stats_ = "SuperX v0.3 frame started";
    return 0;
}

int Context::render_samples(int sample_count) {
    if (current_sample_ >= active_settings_.samples) {
        return 0;
    }
    SxRenderSettings batch = active_settings_;
    batch.samples = std::min(std::max(sample_count, 1), active_settings_.samples - current_sample_);
    batch.seed = active_settings_.seed + static_cast<unsigned int>(current_sample_ * 977);

    std::vector<float> batch_frame;
    std::string batch_stats;
    int code = 0;
    if (device_ == SX_DEVICE_CUDA) {
        code = render_cuda(scene_, batch, cancelled_, batch_frame, batch_stats);
    } else {
        code = render_cpu(scene_, batch, cancelled_, batch_frame, batch_stats);
    }
    if (code != 0) {
        stats_ = batch_stats;
        return code;
    }
    blend_frame(accum_, batch_frame, current_sample_, batch.samples);
    framebuffer_ = accum_;
    current_sample_ += batch.samples;
    stats_ = batch_stats;
    return 0;
}

int Context::progress(SxProgress& out_progress) const {
    out_progress.current_sample = current_sample_;
    out_progress.target_samples = active_settings_.samples;
    out_progress.done = current_sample_ >= active_settings_.samples ? 1 : 0;
    return 0;
}

int Context::end_frame() {
    stats_ = "SuperX v0.3 frame complete";
    return 0;
}

int Context::render_frame(int frame_index, const SxRenderSettings& settings) {
    int code = begin_frame(frame_index, settings);
    if (code != 0) return code;
    while (current_sample_ < active_settings_.samples) {
        code = render_samples(active_settings_.samples - current_sample_);
        if (code != 0) return code;
    }
    return end_frame();
}

int Context::copy_framebuffer(float* out_rgba, std::size_t max_float_count) const {
    if (!out_rgba) return -1;
    if (max_float_count < framebuffer_.size()) {
        stats_ = "framebuffer destination is too small";
        return -2;
    }
    std::copy(framebuffer_.begin(), framebuffer_.end(), out_rgba);
    return 0;
}

int Context::copy_aux_buffer(int buffer_type, float* out_values, std::size_t max_float_count) const {
    if (!out_values) return -1;
    const std::vector<float>* source = &albedo_;
    if (buffer_type == SX_AUX_NORMAL) source = &normal_;
    if (buffer_type == SX_AUX_DEPTH) source = &depth_;
    if (max_float_count < source->size()) return -2;
    std::copy(source->begin(), source->end(), out_values);
    return 0;
}

int Context::device_info(char* out_json, std::size_t max_bytes) const {
    if (!out_json || max_bytes == 0) return -1;
#if defined(SUPERX_ENABLE_CUDA)
    const char* cuda = "true";
#else
    const char* cuda = "false";
#endif
    const char* device = device_ == SX_DEVICE_CUDA ? "CUDA" : "CPU";
    const int written = std::snprintf(out_json, max_bytes, "{\"version\":\"0.3.0\",\"active\":\"%s\",\"cuda_compiled\":%s,\"device_index\":%d}", device, cuda, device_index_);
    return written > 0 ? 0 : -2;
}

void Context::cancel() {
    cancelled_.store(true);
}

const char* Context::stats() const {
    return stats_.c_str();
}

}  // namespace superx

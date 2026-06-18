#include "superx_c_api.h"

#include "superx_context.hh"

extern "C" {

void* sxCreateContext(void) {
    return new superx::Context();
}

void sxDestroyContext(void* context) {
    delete static_cast<superx::Context*>(context);
}

int sxSetDevice(void* context, int device, int device_index) {
    if (!context) return -1;
    return static_cast<superx::Context*>(context)->set_device(device, device_index);
}

int sxUploadScene(void* context, const char* scene_blob, size_t scene_blob_size) {
    if (!context) return -1;
    return static_cast<superx::Context*>(context)->upload_scene(scene_blob, scene_blob_size);
}

int sxBeginFrame(void* context, int frame_index, const SxRenderSettings* settings) {
    if (!context || !settings) return -1;
    return static_cast<superx::Context*>(context)->begin_frame(frame_index, *settings);
}

int sxRenderSamples(void* context, int sample_count) {
    if (!context) return -1;
    return static_cast<superx::Context*>(context)->render_samples(sample_count);
}

int sxGetProgress(void* context, SxProgress* out_progress) {
    if (!context || !out_progress) return -1;
    return static_cast<superx::Context*>(context)->progress(*out_progress);
}

int sxEndFrame(void* context) {
    if (!context) return -1;
    return static_cast<superx::Context*>(context)->end_frame();
}

int sxRenderFrame(void* context, int frame_index, const SxRenderSettings* settings) {
    if (!context || !settings) return -1;
    return static_cast<superx::Context*>(context)->render_frame(frame_index, *settings);
}

int sxGetFramebuffer(void* context, float* out_rgba, size_t max_float_count) {
    if (!context) return -1;
    return static_cast<superx::Context*>(context)->copy_framebuffer(out_rgba, max_float_count);
}

int sxGetAuxBuffer(void* context, int buffer_type, float* out_values, size_t max_float_count) {
    if (!context) return -1;
    return static_cast<superx::Context*>(context)->copy_aux_buffer(buffer_type, out_values, max_float_count);
}

int sxGetDeviceInfo(void* context, char* out_json, size_t max_bytes) {
    if (!context) return -1;
    return static_cast<superx::Context*>(context)->device_info(out_json, max_bytes);
}

void sxCancel(void* context) {
    if (context) {
        static_cast<superx::Context*>(context)->cancel();
    }
}

const char* sxGetStats(void* context) {
    if (!context) return "missing SuperX context";
    return static_cast<superx::Context*>(context)->stats();
}

}

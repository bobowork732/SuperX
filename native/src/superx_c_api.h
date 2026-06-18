#pragma once

#include <stddef.h>
#include <stdint.h>

#if defined(_WIN32) && defined(SUPERX_BUILD_DLL)
#define SUPERX_API __declspec(dllexport)
#elif defined(_WIN32)
#define SUPERX_API __declspec(dllimport)
#else
#define SUPERX_API
#endif

#ifdef __cplusplus
extern "C" {
#endif

typedef enum SxDevice {
    SX_DEVICE_CPU = 0,
    SX_DEVICE_CUDA = 1,
} SxDevice;

typedef enum SxAuxBuffer {
    SX_AUX_ALBEDO = 0,
    SX_AUX_NORMAL = 1,
    SX_AUX_DEPTH = 2,
} SxAuxBuffer;

typedef struct SxRenderSettings {
    int width;
    int height;
    int samples;
    int max_bounces;
    uint32_t seed;
    float pixel_filter_width;
    int denoise;
    float denoise_strength;
    int denoise_passes;
    int transparent_bounces;
    int motion_blur;
    float shutter_open;
    float shutter_close;
    int shutter_samples;
} SxRenderSettings;

typedef struct SxProgress {
    int current_sample;
    int target_samples;
    int done;
} SxProgress;

SUPERX_API void* sxCreateContext(void);
SUPERX_API void sxDestroyContext(void* context);
SUPERX_API int sxSetDevice(void* context, int device, int device_index);
SUPERX_API int sxUploadScene(void* context, const char* scene_blob, size_t scene_blob_size);
SUPERX_API int sxBeginFrame(void* context, int frame_index, const SxRenderSettings* settings);
SUPERX_API int sxRenderSamples(void* context, int sample_count);
SUPERX_API int sxGetProgress(void* context, SxProgress* out_progress);
SUPERX_API int sxEndFrame(void* context);
SUPERX_API int sxGetFramebuffer(void* context, float* out_rgba, size_t max_float_count);
SUPERX_API int sxGetAuxBuffer(void* context, int buffer_type, float* out_values, size_t max_float_count);
SUPERX_API int sxGetDeviceInfo(void* context, char* out_json, size_t max_bytes);
SUPERX_API void sxCancel(void* context);
SUPERX_API const char* sxGetStats(void* context);

/* v0.2 compatibility wrapper: renders a full frame in one call. */
SUPERX_API int sxRenderFrame(void* context, int frame_index, const SxRenderSettings* settings);

#ifdef __cplusplus
}
#endif

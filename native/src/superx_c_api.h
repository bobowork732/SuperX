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

typedef struct SxRenderSettings {
    int width;
    int height;
    int samples;
    int max_bounces;
    uint32_t seed;
} SxRenderSettings;

SUPERX_API void* sxCreateContext(void);
SUPERX_API void sxDestroyContext(void* context);
SUPERX_API int sxSetDevice(void* context, int device, int device_index);
SUPERX_API int sxUploadScene(void* context, const char* scene_blob, size_t scene_blob_size);
SUPERX_API int sxRenderFrame(void* context, int frame_index, const SxRenderSettings* settings);
SUPERX_API int sxGetFramebuffer(void* context, float* out_rgba, size_t max_float_count);
SUPERX_API void sxCancel(void* context);
SUPERX_API const char* sxGetStats(void* context);

#ifdef __cplusplus
}
#endif

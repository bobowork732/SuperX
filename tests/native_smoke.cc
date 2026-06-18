#include <cstring>
#include <iostream>
#include <vector>

#include "superx_c_api.h"

int main() {
    const char* scene =
        "SXSCENE 0.3\n"
        "camera 0 0 4 0 0 -1 1 0 0 0 1 0 0.785398 0 0 0.1 1000 0 10\n"
        "world 0.02 0.02 0.03\n"
        "mat 0.8 0.2 0.1 0 0.5 1 0.01 0 0 0 0 3 0 1.45 0.02 1 1 1 5 1 0 1 1 0.2 0.1 1 0.8 0.65 1 -1 -1\n"
        "light POINT 1 1 1 100 0 2 2 0 0 -1 1 1 0.7 0.15 1 1 1 1 1\n"
        "tri -1 -1 0 1 -1 0 0 1 0 0 0 1 0 0 1 0 0 1 0 0 1 0 0.5 1 0 0 0 0\n";

    void* ctx = sxCreateContext();
    SxRenderSettings settings{};
    settings.width = 8;
    settings.height = 8;
    settings.samples = 4;
    settings.max_bounces = 2;
    settings.seed = 7;
    settings.pixel_filter_width = 1.0f;
    settings.transparent_bounces = 8;
    settings.shutter_samples = 1;

    std::vector<float> pixels(8 * 8 * 4);
    int code = sxUploadScene(ctx, scene, std::strlen(scene));
    code |= sxBeginFrame(ctx, 1, &settings);
    code |= sxRenderSamples(ctx, 2);
    SxProgress progress{};
    code |= sxGetProgress(ctx, &progress);
    code |= sxRenderSamples(ctx, 2);
    code |= sxEndFrame(ctx);
    code |= sxGetFramebuffer(ctx, pixels.data(), pixels.size());

    char info[512]{};
    code |= sxGetDeviceInfo(ctx, info, sizeof(info));
    std::cout << sxGetStats(ctx) << "\n";
    std::cout << "progress " << progress.current_sample << "/" << progress.target_samples << "\n";
    std::cout << info << "\n";
    sxDestroyContext(ctx);
    return code == 0 ? 0 : 1;
}

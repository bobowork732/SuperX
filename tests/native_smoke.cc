#include <iostream>
#include <vector>

#include "superx_c_api.h"

int main() {
    const char* scene =
        "SXSCENE 0.2\n"
        "camera 0 0 4 0 0 -1 1 0 0 0 1 0 0.785398\n"
        "world 0.02 0.02 0.03\n"
        "mat 0.8 0.2 0.1 0 0.5 1 0 0 0 0\n"
        "light POINT 1 1 1 100 0 2 2 0 0 -1 1 1 0.7 0.15\n"
        "tri -1 -1 0 1 -1 0 0 1 0 0 0 1 0 0 1 0 0 1 0 0 1 0 0.5 1 0\n";

    void* ctx = sxCreateContext();
    SxRenderSettings settings{8, 8, 2, 2, 7};
    std::vector<float> pixels(8 * 8 * 4);
    int code = sxUploadScene(ctx, scene, std::char_traits<char>::length(scene));
    code |= sxRenderFrame(ctx, 1, &settings);
    code |= sxGetFramebuffer(ctx, pixels.data(), pixels.size());
    std::cout << sxGetStats(ctx) << "\n";
    sxDestroyContext(ctx);
    return code == 0 ? 0 : 1;
}

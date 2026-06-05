#include "superx_context.hh"

namespace superx {

int render_cuda(const Scene& scene, const SxRenderSettings& settings, std::atomic<bool>& cancelled, std::vector<float>& framebuffer, std::string& stats) {
    stats = "SuperX CUDA backend is present but v0.2 uses the CPU kernel until CUDA kernels are completed";
    return render_cpu(scene, settings, cancelled, framebuffer, stats);
}

}  // namespace superx

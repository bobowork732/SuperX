#include <iostream>

#include "core/renderer.hh"

int main() {
    superx::RenderConfig config;
    config.device = "AUTO";
    superx::Renderer renderer;
    renderer.init(config);
    renderer.load_scene_bundle("examples/example_config.json");
    renderer.render_frame(1);
    renderer.write_png("builds/superx_preview.png");
    std::cout << "SuperX sample render completed\n";
    return 0;
}

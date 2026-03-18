#pragma once

#include "superx/core/types.hpp"

#include <string>
#include <vector>

namespace superx::renderer {

enum class RenderLightType {
    Directional,
    Point,
    Spot,
    Area
};

enum class ComputeBackend {
    CPU,
    GPU
};

struct DenoiseSettings {
    bool enabled {false};
    std::string provider {"OpenImageDenoise"};
};

struct MotionBlurSettings {
    bool enabled {false};
    float shutterOpen {0.0F};
    float shutterClose {0.5F};
};

struct RenderSettings {
    Resolution outputResolution {1920, 1080};
    Resolution viewportResolution {640, 360};
    int sampleCount {64};
    DenoiseSettings denoise {};
    MotionBlurSettings motionBlur {};
    ComputeBackend backend {ComputeBackend::GPU};
};

struct RenderTexture {
    Identifier id;
    std::string assetPath;
};

struct RenderMaterial {
    Identifier id;
    std::string name;
    Vec3 baseColor {1.0F, 1.0F, 1.0F};
    std::vector<Identifier> textureIds;
};

struct RenderMesh {
    Identifier id;
    std::string name;
    Identifier materialId;
};

struct RenderCamera {
    Identifier id;
    std::string name;
    Vec3 position {};
    float fieldOfViewDegrees {60.0F};
};

struct RenderLight {
    Identifier id;
    std::string name;
    RenderLightType type {RenderLightType::Point};
    Vec3 color {1.0F, 1.0F, 1.0F};
    float intensity {1.0F};
};

struct RenderScene {
    std::string name;
    std::vector<RenderMesh> meshes;
    std::vector<RenderMaterial> materials;
    std::vector<RenderTexture> textures;
    std::vector<RenderLight> lights;
    std::vector<RenderCamera> cameras;
};

struct ProgressiveFrame {
    Resolution resolution {640, 360};
    float completion {0.0F};
    bool complete {false};
    std::string status;
};

RenderScene makeSampleScene();

} // namespace superx::renderer

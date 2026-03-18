#include "superx/renderer/render_scene.hpp"

namespace superx::renderer {

RenderScene makeSampleScene() {
    return RenderScene {
        .name = "StudioValidationScene",
        .meshes = {
            {"mesh-floor", "GroundPlane", "material-floor"},
            {"mesh-sphere", "TexturedSphere", "material-sphere"},
            {"mesh-cube", "MetalCube", "material-metal"},
        },
        .materials = {
            {"material-floor", "FloorMaterial", {0.7F, 0.7F, 0.7F}, {"texture-floor"}},
            {"material-sphere", "SphereMaterial", {1.0F, 0.9F, 0.8F}, {"texture-albedo"}},
            {"material-metal", "MetalMaterial", {0.8F, 0.82F, 0.85F}, {}},
        },
        .textures = {
            {"texture-floor", "assets/checker.png"},
            {"texture-albedo", "assets/audioicon.svg"},
        },
        .lights = {
            {"light-sun", "SunLight", RenderLightType::Directional, {1.0F, 0.98F, 0.95F}, 6.0F},
            {"light-point", "PointPractical", RenderLightType::Point, {1.0F, 0.8F, 0.7F}, 50.0F},
            {"light-spot", "SpotKey", RenderLightType::Spot, {0.8F, 0.9F, 1.0F}, 32.0F},
            {"light-area", "AreaFill", RenderLightType::Area, {1.0F, 1.0F, 1.0F}, 18.0F},
        },
        .cameras = {
            {"camera-editor", "EditorCamera", {0.0F, 1.5F, 5.0F}, 60.0F},
            {"camera-closeup", "CloseupCamera", {1.5F, 1.0F, 2.5F}, 40.0F},
        },
    };
}

} // namespace superx::renderer

#include "superx/io/import/fbx_importer.hpp"

namespace superx::io::importing {

std::string FbxImporter::name() const {
    return "FBX Importer";
}

ImportResult FbxImporter::importAsset(const std::string& path) const {
    return ImportResult {
        .kind = ImportKind::Fbx,
        .summary = "FBX scene import placeholder with cameras, lights, animation tracks, bones, and shape keys preserved in mapping.",
        .mapping = {
            .sourceAssetId = "import-fbx-scene",
            .sourcePath = path,
            .sceneNodes = {
                {"fbx-node-root", "FbxRoot", scene::ObjectType::Mesh, {}, {}},
                {"fbx-node-camera", "FbxCameraNode", scene::ObjectType::Camera, {}, {}},
                {"fbx-node-light", "FbxLightNode", scene::ObjectType::Light, {}, {}},
            },
            .materials = {{"FbxMaterial", {0.9F, 0.85F, 0.8F}, {{"FbxTexture", "assets/checker.png"}}}},
            .textures = {{"FbxTexture", "assets/checker.png"}},
            .lights = {{"FbxKeyLight", scene::LightType::Spot, {1.0F, 0.95F, 0.9F}, 24.0F}},
            .cameras = {{"FbxCamera", 45.0F, {0.0F, 1.5F, 4.0F}}},
            .animationTracks = {{"FbxRoot", "transform"}, {"FbxCamera", "fov"}, {"FbxKeyLight", "intensity"}},
            .bones = {"Hip", "Spine", "Head"},
            .shapeKeys = {"Smile", "BlinkLeft", "BlinkRight"},
        },
    };
}

} // namespace superx::io::importing

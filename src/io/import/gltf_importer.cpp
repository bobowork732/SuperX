#include "superx/io/import/gltf_importer.hpp"

namespace superx::io::importing {

std::string GltfImporter::name() const {
    return "glTF Importer";
}

ImportResult GltfImporter::importAsset(const std::string& path) const {
    return ImportResult {
        .kind = ImportKind::Gltf,
        .summary = "glTF scene import placeholder with PBR materials, cameras, punctual lights, skinning, and animation channel mapping.",
        .mapping = {
            .sourceAssetId = "import-gltf-scene",
            .sourcePath = path,
            .sceneNodes = {{"gltf-node-root", "GltfRoot", scene::ObjectType::Mesh, {}, {}}},
            .materials = {{"GltfMaterial", {0.8F, 0.9F, 1.0F}, {{"GltfBaseColor", "assets/checker.png"}}}},
            .textures = {{"GltfBaseColor", "assets/checker.png"}},
            .lights = {{"GltfSun", scene::LightType::Sun, {1.0F, 1.0F, 0.95F}, 8.0F}},
            .cameras = {{"GltfCamera", 50.0F, {0.0F, 2.0F, 6.0F}}},
            .animationTracks = {{"GltfRoot", "transform"}, {"GltfMaterial", "baseColor"}},
            .bones = {"RootJoint", "ArmJoint"},
            .shapeKeys = {"JawOpen"},
        },
    };
}

} // namespace superx::io::importing

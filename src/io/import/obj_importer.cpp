#include "superx/io/import/obj_importer.hpp"

namespace superx::io::importing {

std::string ObjImporter::name() const {
    return "OBJ Importer";
}

ImportResult ObjImporter::importAsset(const std::string& path) const {
    return ImportResult {
        .kind = ImportKind::Obj,
        .summary = "OBJ mesh import placeholder with sphere.obj handling and material slot mapping.",
        .mapping = {
            .sourceAssetId = "import-obj-sphere",
            .sourcePath = path,
            .sceneNodes = {{"obj-node-sphere", "ImportedSphere", scene::ObjectType::Mesh, {}, {}}},
            .materials = {{"ObjMaterial", {1.0F, 1.0F, 1.0F}, {{"ObjTexture", "assets/checker.png"}}}},
            .textures = {{"ObjTexture", "assets/checker.png"}},
            .lights = {},
            .cameras = {},
            .animationTracks = {},
            .bones = {},
            .shapeKeys = {},
        },
    };
}

} // namespace superx::io::importing

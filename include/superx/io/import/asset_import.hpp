#pragma once

#include "superx/core/types.hpp"
#include "superx/scene/scene.hpp"

#include <string>
#include <vector>

namespace superx::io::importing {

enum class ImportKind {
    Obj,
    Fbx,
    Gltf
};

struct ImportTrack {
    std::string target;
    std::string channel;
};

struct ImportedAssetMapping {
    Identifier sourceAssetId;
    std::string sourcePath;
    std::vector<scene::SceneNode> sceneNodes;
    std::vector<scene::Material> materials;
    std::vector<scene::Texture> textures;
    std::vector<scene::Light> lights;
    std::vector<scene::Camera> cameras;
    std::vector<ImportTrack> animationTracks;
    std::vector<std::string> bones;
    std::vector<std::string> shapeKeys;
};

struct ImportResult {
    ImportKind kind {ImportKind::Obj};
    std::string summary;
    ImportedAssetMapping mapping;
};

class AssetImporter {
public:
    virtual ~AssetImporter() = default;
    [[nodiscard]] virtual std::string name() const = 0;
    [[nodiscard]] virtual ImportResult importAsset(const std::string& path) const = 0;
};

} // namespace superx::io::importing

#include "scene_loader.hh"

namespace superx {

SceneAsset SceneLoader::load_bundle(const std::string& bundle_path) const {
    SceneAsset asset;
    asset.meshes.push_back(bundle_path + ":mesh");
    asset.materials.push_back("principled_pbr");
    asset.textures.push_back("base_color.png");
    return asset;
}

}  // namespace superx

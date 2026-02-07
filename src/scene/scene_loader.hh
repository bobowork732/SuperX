#pragma once

#include <string>
#include <vector>

namespace superx {

struct SceneAsset {
    std::vector<std::string> meshes;
    std::vector<std::string> materials;
    std::vector<std::string> textures;
};

class SceneLoader {
public:
    SceneAsset load_bundle(const std::string& bundle_path) const;
};

}  // namespace superx

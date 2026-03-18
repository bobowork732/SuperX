#pragma once

#include <string>
#include <vector>

namespace superx {

struct Vec3 {
    float x {0.0F};
    float y {0.0F};
    float z {0.0F};
};

struct Resolution {
    int width {1280};
    int height {720};
};

using Identifier = std::string;

enum class AssetFormat {
    Obj,
    Fbx,
    Gltf,
    Supxr,
    Unknown
};

} // namespace superx

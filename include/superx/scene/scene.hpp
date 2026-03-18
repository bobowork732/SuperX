#pragma once

#include "superx/core/types.hpp"

#include <string>
#include <vector>

namespace superx::scene {

enum class LightType {
    Sun,
    Point,
    Spot,
    Area
};

enum class ObjectType {
    Mesh,
    Camera,
    Light
};

struct Transform {
    Vec3 translation {};
    Vec3 rotationEulerDegrees {};
    Vec3 scale {1.0F, 1.0F, 1.0F};
};

struct Texture {
    Identifier name;
    std::string sourcePath;
};

struct Material {
    Identifier name;
    Vec3 baseColor {1.0F, 1.0F, 1.0F};
    std::vector<Texture> textures;
};

struct Light {
    Identifier name;
    LightType type {LightType::Point};
    Vec3 color {1.0F, 1.0F, 1.0F};
    float intensity {1.0F};
};

struct Camera {
    Identifier name;
    float fieldOfViewDegrees {60.0F};
    Vec3 position {};
};

struct SceneNode {
    Identifier id;
    Identifier name;
    ObjectType type {ObjectType::Mesh};
    Transform localTransform {};
    std::vector<SceneNode> children;
};

class Scene {
public:
    [[nodiscard]] const std::vector<SceneNode>& nodes() const;
    [[nodiscard]] const std::vector<Light>& lights() const;
    [[nodiscard]] const std::vector<Material>& materials() const;
    [[nodiscard]] const std::vector<Texture>& textures() const;
    [[nodiscard]] const Camera& activeCamera() const;
    [[nodiscard]] std::string summary() const;
    [[nodiscard]] std::string creationFlowSummary() const;

private:
    std::vector<SceneNode> nodes_ {{SceneNode{"node-root", "Root", ObjectType::Mesh, {}, {}}}};
    std::vector<Light> lights_ {{Light{"KeyLight", LightType::Sun, {1.0F, 1.0F, 1.0F}, 10.0F}}};
    std::vector<Material> materials_ {{Material{"DefaultMaterial", {1.0F, 1.0F, 1.0F}, {}}}};
    std::vector<Texture> textures_ {{Texture{"Checker", "assets/checker.png"}}};
    Camera activeCamera_ {"EditorCamera", 60.0F, {0.0F, 1.0F, 5.0F}};
};

} // namespace superx::scene

#include "superx/scene/scene.hpp"

namespace superx::scene {

const std::vector<SceneNode>& Scene::nodes() const {
    return nodes_;
}

const std::vector<Light>& Scene::lights() const {
    return lights_;
}

const std::vector<Material>& Scene::materials() const {
    return materials_;
}

const std::vector<Texture>& Scene::textures() const {
    return textures_;
}

const Camera& Scene::activeCamera() const {
    return activeCamera_;
}

std::string Scene::summary() const {
    return "Scene graph scaffold includes objects with transforms, mesh references, cameras, materials, textures, and sun/point/spot/area light coverage.";
}

std::string Scene::creationFlowSummary() const {
    return "Scene creation flows support adding mesh, camera, and light objects with editable transforms for gizmo-driven authoring.";
}

} // namespace superx::scene

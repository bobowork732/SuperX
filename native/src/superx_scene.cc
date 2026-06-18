#include "superx_scene.hh"

#include <sstream>

namespace superx {

namespace {

LightType parse_light_type(const std::string& token) {
    if (token == "SUN") return LightType::Sun;
    if (token == "SPOT") return LightType::Spot;
    if (token == "AREA") return LightType::Area;
    return LightType::Point;
}

}  // namespace

bool parse_scene_blob(const char* bytes, std::size_t length, Scene& out_scene, std::string& out_error) {
    if (!bytes || length == 0) {
        out_error = "empty scene blob";
        return false;
    }

    Scene scene;
    std::istringstream input(std::string(bytes, length));
    std::string line;
    std::string tag;

    if (!std::getline(input, line) || (line.rfind("SXSCENE 0.3", 0) != 0 && line.rfind("SXSCENE 0.2", 0) != 0)) {
        out_error = "missing SXSCENE 0.3 header";
        return false;
    }
    const bool v03 = line.rfind("SXSCENE 0.3", 0) == 0;

    while (std::getline(input, line)) {
        if (line.empty()) continue;
        std::istringstream row(line);
        row >> tag;
        if (tag == "camera") {
            Camera camera;
            row >> camera.origin.x >> camera.origin.y >> camera.origin.z;
            row >> camera.forward.x >> camera.forward.y >> camera.forward.z;
            row >> camera.right.x >> camera.right.y >> camera.right.z;
            row >> camera.up.x >> camera.up.y >> camera.up.z;
            row >> camera.fov_y;
            if (v03) {
                row >> camera.shift_x >> camera.shift_y >> camera.clip_start >> camera.clip_end >> camera.aperture_radius >> camera.focus_distance;
            }
            camera.forward = normalize(camera.forward);
            camera.right = normalize(camera.right);
            camera.up = normalize(camera.up);
            scene.camera = camera;
            scene.has_camera = true;
        } else if (tag == "world") {
            row >> scene.world_color.x >> scene.world_color.y >> scene.world_color.z;
        } else if (tag == "mat") {
            Material material;
            row >> material.base_color.x >> material.base_color.y >> material.base_color.z;
            row >> material.metallic >> material.roughness >> material.alpha;
            if (v03) {
                int shadow = 1;
                row >> material.alpha_threshold;
                row >> material.emission_color.x >> material.emission_color.y >> material.emission_color.z;
                row >> material.emission_strength >> material.glow_radius;
                row >> material.transmission >> material.ior >> material.glass_roughness;
                row >> material.absorption_color.x >> material.absorption_color.y >> material.absorption_color.z >> material.absorption_distance;
                row >> shadow >> material.sss_weight >> material.sss_scale;
                row >> material.sss_radius.x >> material.sss_radius.y >> material.sss_radius.z;
                row >> material.sss_color.x >> material.sss_color.y >> material.sss_color.z;
                row >> material.normal_strength >> material.base_color_texture >> material.normal_texture;
                material.transparent_shadows = shadow != 0;
            } else {
                row >> material.emission_color.x >> material.emission_color.y >> material.emission_color.z;
                row >> material.emission_strength;
            }
            scene.materials.push_back(material);
        } else if (tag == "light") {
            std::string light_type;
            Light light;
            row >> light_type;
            light.type = parse_light_type(light_type);
            row >> light.color.x >> light.color.y >> light.color.z >> light.energy;
            row >> light.position.x >> light.position.y >> light.position.z;
            row >> light.direction.x >> light.direction.y >> light.direction.z;
            row >> light.size >> light.size_y >> light.spot_angle >> light.spot_blend;
            if (v03) {
                int visible = 1, diffuse = 1, glossy = 1;
                row >> light.samples >> light.softness >> visible >> diffuse >> glossy;
                light.visible = visible != 0;
                light.diffuse = diffuse != 0;
                light.glossy = glossy != 0;
            }
            light.direction = normalize(light.direction);
            scene.lights.push_back(light);
        } else if (tag == "tri") {
            Triangle tri;
            row >> tri.v0.x >> tri.v0.y >> tri.v0.z;
            row >> tri.v1.x >> tri.v1.y >> tri.v1.z;
            row >> tri.v2.x >> tri.v2.y >> tri.v2.z;
            row >> tri.n0.x >> tri.n0.y >> tri.n0.z;
            row >> tri.n1.x >> tri.n1.y >> tri.n1.z;
            row >> tri.n2.x >> tri.n2.y >> tri.n2.z;
            row >> tri.uv0[0] >> tri.uv0[1] >> tri.uv1[0] >> tri.uv1[1] >> tri.uv2[0] >> tri.uv2[1];
            row >> tri.material_index;
            if (v03) {
                row >> tri.motion.x >> tri.motion.y >> tri.motion.z;
            }
            scene.triangles.push_back(tri);
        }
    }

    if (scene.materials.empty()) {
        scene.materials.push_back(Material{});
    }

    out_scene = std::move(scene);
    return true;
}

}  // namespace superx

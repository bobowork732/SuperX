#include "superx_context.hh"

#include <algorithm>
#include <atomic>
#include <cmath>
#include <random>
#include <sstream>

#include "superx_bvh.hh"
#include "superx_bsdf.hh"
#include "superx_lights.hh"

namespace superx {

namespace {

constexpr float kPi = 3.14159265358979323846f;
constexpr float kEpsilon = 1.0e-4f;

Vec3 triangle_normal(const Triangle& tri, const Hit& hit) {
    const float w = 1.0f - hit.u - hit.v;
    Vec3 normal = tri.n0 * w + tri.n1 * hit.u + tri.n2 * hit.v;
    if (length(normal) <= 0.0f) {
        normal = cross(tri.v1 - tri.v0, tri.v2 - tri.v0);
    }
    return normalize(normal);
}

bool shadowed(const Bvh& bvh, const Vec3& point, const Vec3& wi, float max_t) {
    Hit shadow_hit;
    return bvh.intersect({point + wi * kEpsilon, wi}, max_t, shadow_hit);
}

Vec3 direct_lighting(const Scene& scene, const Bvh& bvh, const Vec3& point, const Vec3& normal, const Vec3& base) {
    Vec3 total;
    for (const Light& light : scene.lights) {
        float distance = 0.0f;
        const Vec3 wi = superx_light_direction(light, point, distance);
        const float n_dot_l = std::max(dot(normal, wi), 0.0f);
        if (n_dot_l <= 0.0f || shadowed(bvh, point, wi, distance - kEpsilon)) {
            continue;
        }
        const float weight = superx_light_weight(light, point, wi);
        total += base * light.color * (weight * n_dot_l);
    }
    return total;
}

Vec3 trace(const Scene& scene, const Bvh& bvh, Ray ray, std::mt19937& rng, int max_bounces) {
    std::uniform_real_distribution<float> uniform(0.0f, 1.0f);
    Vec3 radiance;
    Vec3 throughput = {1.0f, 1.0f, 1.0f};

    for (int bounce = 0; bounce < max_bounces; ++bounce) {
        Hit hit;
        if (!bvh.intersect(ray, 1.0e30f, hit)) {
            radiance += throughput * scene.world_color;
            break;
        }

        const Triangle& tri = scene.triangles[hit.triangle_index];
        const int mat_index = std::clamp(tri.material_index, 0, static_cast<int>(scene.materials.size()) - 1);
        const Material& material = scene.materials[mat_index];
        const Vec3 point = ray.origin + ray.direction * hit.t;
        Vec3 normal = triangle_normal(tri, hit);
        if (dot(normal, ray.direction) > 0.0f) {
            normal = -1.0f * normal;
        }

        if (material.alpha < 1.0f && uniform(rng) > material.alpha) {
            ray.origin = point + ray.direction * kEpsilon;
            continue;
        }

        const Vec3 base = superx_material_base_color(material);
        radiance += throughput * superx_emission(material);
        radiance += throughput * direct_lighting(scene, bvh, point + normal * kEpsilon, normal, base);

        if (bounce == max_bounces - 1) {
            break;
        }

        Vec3 next_dir = superx_cosine_sample_hemisphere(normal, uniform(rng), uniform(rng));
        if (material.metallic > 0.0f && uniform(rng) < material.metallic) {
            const Vec3 reflected = ray.direction - normal * (2.0f * dot(ray.direction, normal));
            const float rough = std::clamp(material.roughness, 0.04f, 1.0f);
            next_dir = normalize(reflected * (1.0f - rough) + next_dir * rough);
        }

        throughput = throughput * base;
        ray = {point + next_dir * kEpsilon, next_dir};

        if (bounce >= 3) {
            const float keep = std::min(std::max({throughput.x, throughput.y, throughput.z}), 0.95f);
            if (uniform(rng) > keep) {
                break;
            }
            throughput = throughput / std::max(keep, kEpsilon);
        }
    }

    return radiance;
}

Ray camera_ray(const Camera& camera, int width, int height, float x, float y) {
    const float aspect = static_cast<float>(width) / std::max(height, 1);
    const float half_y = std::tan(camera.fov_y * 0.5f);
    const float half_x = half_y * aspect;
    const float px = (2.0f * x / std::max(width, 1) - 1.0f) * half_x;
    const float py = (1.0f - 2.0f * y / std::max(height, 1)) * half_y;
    return {camera.origin, normalize(camera.forward + camera.right * px + camera.up * py)};
}

}  // namespace

int render_cpu(const Scene& scene, const SxRenderSettings& settings, std::atomic<bool>& cancelled, std::vector<float>& framebuffer, std::string& stats) {
    const int width = std::max(settings.width, 1);
    const int height = std::max(settings.height, 1);
    const int samples = std::max(settings.samples, 1);
    const int max_bounces = std::max(settings.max_bounces, 1);
    framebuffer.assign(static_cast<std::size_t>(width) * height * 4, 0.0f);

    if (!scene.has_camera) {
        stats = "SuperX scene has no camera";
        return -1;
    }

    Bvh bvh;
    bvh.build(&scene);

    for (int y = 0; y < height; ++y) {
        if (cancelled.load()) {
            stats = "SuperX render cancelled";
            return -2;
        }
        for (int x = 0; x < width; ++x) {
            std::mt19937 rng(settings.seed ^ (x * 73856093u) ^ (y * 19349663u));
            std::uniform_real_distribution<float> uniform(0.0f, 1.0f);
            Vec3 color;
            for (int sample = 0; sample < samples; ++sample) {
                Ray ray = camera_ray(scene.camera, width, height, x + uniform(rng), y + uniform(rng));
                color += trace(scene, bvh, ray, rng, max_bounces);
            }
            color = color / static_cast<float>(samples);
            const std::size_t offset = (static_cast<std::size_t>(y) * width + x) * 4;
            framebuffer[offset + 0] = color.x;
            framebuffer[offset + 1] = color.y;
            framebuffer[offset + 2] = color.z;
            framebuffer[offset + 3] = 1.0f;
        }
    }

    std::ostringstream out;
    out << "SuperX CPU rendered " << width << "x" << height << " with " << samples << " spp";
    stats = out.str();
    return 0;
}

#if !defined(SUPERX_ENABLE_CUDA)
int render_cuda(const Scene&, const SxRenderSettings&, std::atomic<bool>&, std::vector<float>&, std::string& stats) {
    stats = "SuperX CUDA backend was not compiled";
    return -1;
}
#endif

}  // namespace superx

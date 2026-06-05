#include "superx_bvh.hh"

#include <limits>

namespace superx {

namespace {

constexpr float kEpsilon = 1.0e-4f;

bool intersect_triangle(const Ray& ray, const Triangle& tri, float max_t, Hit& out_hit) {
    const Vec3 e1 = tri.v1 - tri.v0;
    const Vec3 e2 = tri.v2 - tri.v0;
    const Vec3 p = cross(ray.direction, e2);
    const float det = dot(e1, p);
    if (det > -kEpsilon && det < kEpsilon) {
        return false;
    }

    const float inv_det = 1.0f / det;
    const Vec3 tvec = ray.origin - tri.v0;
    const float u = dot(tvec, p) * inv_det;
    if (u < 0.0f || u > 1.0f) {
        return false;
    }

    const Vec3 q = cross(tvec, e1);
    const float v = dot(ray.direction, q) * inv_det;
    if (v < 0.0f || u + v > 1.0f) {
        return false;
    }

    const float t = dot(e2, q) * inv_det;
    if (t <= kEpsilon || t >= max_t) {
        return false;
    }

    out_hit.t = t;
    out_hit.u = u;
    out_hit.v = v;
    return true;
}

}  // namespace

void Bvh::build(const Scene* scene) {
    scene_ = scene;
}

bool Bvh::intersect(const Ray& ray, float max_t, Hit& out_hit) const {
    if (!scene_) {
        return false;
    }

    bool found = false;
    float best_t = max_t;
    Hit best;
    for (int i = 0; i < static_cast<int>(scene_->triangles.size()); ++i) {
        Hit hit;
        if (intersect_triangle(ray, scene_->triangles[i], best_t, hit)) {
            hit.triangle_index = i;
            best = hit;
            best_t = hit.t;
            found = true;
        }
    }

    if (found) {
        out_hit = best;
    }
    return found;
}

}  // namespace superx

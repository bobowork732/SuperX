#pragma once

#include <vector>

#include "superx_math.hh"
#include "superx_scene.hh"

namespace superx {

struct Hit {
    float t = 0.0f;
    int triangle_index = -1;
    float u = 0.0f;
    float v = 0.0f;
};

class Bvh {
public:
    void build(const Scene* scene);
    bool intersect(const Ray& ray, float max_t, Hit& out_hit) const;

private:
    const Scene* scene_ = nullptr;
};

}  // namespace superx

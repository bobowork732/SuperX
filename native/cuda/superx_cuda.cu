#include "superx_context.hh"

#include <cuda_runtime.h>

#include <algorithm>
#include <vector>

namespace superx {

namespace {

struct DVec3 {
    float x, y, z;
};

struct DTriangle {
    DVec3 v0, v1, v2;
    DVec3 n0, n1, n2;
    int material_index;
};

struct DMaterial {
    DVec3 base_color;
    float alpha;
    DVec3 emission_color;
    float emission_strength;
};

struct DLight {
    int type;
    DVec3 color;
    float energy;
    DVec3 position;
    DVec3 direction;
    float size;
    float size_y;
    float spot_angle;
    float spot_blend;
};

struct DCamera {
    DVec3 origin;
    DVec3 forward;
    DVec3 right;
    DVec3 up;
    float fov_y;
    float shift_x;
    float shift_y;
};

__device__ DVec3 add(DVec3 a, DVec3 b) { return {a.x + b.x, a.y + b.y, a.z + b.z}; }
__device__ DVec3 sub(DVec3 a, DVec3 b) { return {a.x - b.x, a.y - b.y, a.z - b.z}; }
__device__ DVec3 mul(DVec3 a, float b) { return {a.x * b, a.y * b, a.z * b}; }
__device__ DVec3 mulv(DVec3 a, DVec3 b) { return {a.x * b.x, a.y * b.y, a.z * b.z}; }
__device__ float dot(DVec3 a, DVec3 b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
__device__ DVec3 cross(DVec3 a, DVec3 b) {
    return {a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x};
}
__device__ float len(DVec3 a) { return sqrtf(dot(a, a)); }
__device__ DVec3 norm(DVec3 a) {
    const float l = len(a);
    return l > 0.0f ? mul(a, 1.0f / l) : DVec3{0.0f, 0.0f, 0.0f};
}

__device__ bool intersect_tri(DVec3 ro, DVec3 rd, const DTriangle& tri, float max_t, float& out_t, DVec3& out_n) {
    const float eps = 1.0e-4f;
    DVec3 e1 = sub(tri.v1, tri.v0);
    DVec3 e2 = sub(tri.v2, tri.v0);
    DVec3 p = cross(rd, e2);
    float det = dot(e1, p);
    if (det > -eps && det < eps) return false;
    float inv_det = 1.0f / det;
    DVec3 tvec = sub(ro, tri.v0);
    float u = dot(tvec, p) * inv_det;
    if (u < 0.0f || u > 1.0f) return false;
    DVec3 q = cross(tvec, e1);
    float v = dot(rd, q) * inv_det;
    if (v < 0.0f || u + v > 1.0f) return false;
    float t = dot(e2, q) * inv_det;
    if (t <= eps || t >= max_t) return false;
    float w = 1.0f - u - v;
    out_t = t;
    out_n = norm(add(add(mul(tri.n0, w), mul(tri.n1, u)), mul(tri.n2, v)));
    return true;
}

__global__ void render_kernel(
    float* framebuffer,
    int width,
    int height,
    int samples,
    DCamera camera,
    DTriangle* triangles,
    int triangle_count,
    DMaterial* materials,
    int material_count,
    DLight* lights,
    int light_count,
    DVec3 world_color) {
    int x = blockIdx.x * blockDim.x + threadIdx.x;
    int y = blockIdx.y * blockDim.y + threadIdx.y;
    if (x >= width || y >= height) return;

    float aspect = static_cast<float>(width) / max(height, 1);
    float half_y = tanf(camera.fov_y * 0.5f);
    float half_x = half_y * aspect;
    DVec3 color{0.0f, 0.0f, 0.0f};

    for (int s = 0; s < max(samples, 1); ++s) {
        float jx = (static_cast<float>((x * 1973 + y * 9277 + s * 26699) & 1023) / 1024.0f);
        float jy = (static_cast<float>((x * 2137 + y * 9109 + s * 17747) & 1023) / 1024.0f);
        float px = (2.0f * (x + jx) / max(width, 1) - 1.0f + camera.shift_x * 2.0f) * half_x;
        float py = (1.0f - 2.0f * (y + jy) / max(height, 1) + camera.shift_y * 2.0f) * half_y;
        DVec3 ro = camera.origin;
        DVec3 rd = norm(add(add(camera.forward, mul(camera.right, px)), mul(camera.up, py)));

        float best_t = 1.0e30f;
        int best_i = -1;
        DVec3 best_n{0.0f, 0.0f, 1.0f};
        for (int i = 0; i < triangle_count; ++i) {
            float t = 0.0f;
            DVec3 n;
            if (intersect_tri(ro, rd, triangles[i], best_t, t, n)) {
                best_t = t;
                best_i = i;
                best_n = n;
            }
        }

        if (best_i < 0) {
            color = add(color, world_color);
            continue;
        }

        const DTriangle tri = triangles[best_i];
        const int mat_i = min(max(tri.material_index, 0), max(material_count - 1, 0));
        const DMaterial mat = materials[mat_i];
        DVec3 point = add(ro, mul(rd, best_t));
        DVec3 base = mat.base_color;
        DVec3 direct{0.0f, 0.0f, 0.0f};
        if (mat.emission_strength > 0.0f) {
            direct = add(direct, mul(mat.emission_color, mat.emission_strength));
        }
        for (int li = 0; li < light_count; ++li) {
            DLight light = lights[li];
            DVec3 wi;
            float dist = 1.0e20f;
            float attenuation = 1.0f;
            if (light.type == 0) {
                wi = norm(mul(light.direction, -1.0f));
            } else {
                DVec3 to_light = sub(light.position, point);
                dist = max(len(to_light), 1.0e-4f);
                wi = mul(to_light, 1.0f / dist);
                attenuation = 1.0f / max(dist * dist, 1.0e-4f);
            }
            float ndotl = max(dot(best_n, wi), 0.0f);
            direct = add(direct, mulv(base, mul(light.color, light.energy * attenuation * ndotl)));
        }
        color = add(color, direct);
    }

    color = mul(color, 1.0f / max(samples, 1));
    int offset = (y * width + x) * 4;
    framebuffer[offset + 0] = color.x;
    framebuffer[offset + 1] = color.y;
    framebuffer[offset + 2] = color.z;
    framebuffer[offset + 3] = 1.0f;
}

template <typename T>
bool upload_vector(const std::vector<T>& host, T** device) {
    *device = nullptr;
    if (host.empty()) return true;
    if (cudaMalloc(reinterpret_cast<void**>(device), sizeof(T) * host.size()) != cudaSuccess) return false;
    if (cudaMemcpy(*device, host.data(), sizeof(T) * host.size(), cudaMemcpyHostToDevice) != cudaSuccess) return false;
    return true;
}

DVec3 cv(const Vec3& v) {
    return {v.x, v.y, v.z};
}

int lt(const Light& light) {
    if (light.type == LightType::Sun) return 0;
    if (light.type == LightType::Point) return 1;
    if (light.type == LightType::Spot) return 2;
    return 3;
}

}  // namespace

int render_cuda(const Scene& scene, const SxRenderSettings& settings, std::atomic<bool>& cancelled, std::vector<float>& framebuffer, std::string& stats) {
    if (cancelled.load()) {
        stats = "SuperX CUDA render cancelled";
        return -1;
    }

    const int width = std::max(settings.width, 1);
    const int height = std::max(settings.height, 1);
    framebuffer.assign(static_cast<std::size_t>(width) * height * 4, 0.0f);

    std::vector<DTriangle> h_triangles;
    h_triangles.reserve(scene.triangles.size());
    for (const Triangle& tri : scene.triangles) {
        h_triangles.push_back({cv(tri.v0), cv(tri.v1), cv(tri.v2), cv(tri.n0), cv(tri.n1), cv(tri.n2), tri.material_index});
    }

    std::vector<DMaterial> h_materials;
    h_materials.reserve(scene.materials.size());
    for (const Material& mat : scene.materials) {
        h_materials.push_back({cv(mat.base_color), mat.alpha, cv(mat.emission_color), mat.emission_strength});
    }
    if (h_materials.empty()) {
        h_materials.push_back({{0.8f, 0.8f, 0.8f}, 1.0f, {0.0f, 0.0f, 0.0f}, 0.0f});
    }

    std::vector<DLight> h_lights;
    h_lights.reserve(scene.lights.size());
    for (const Light& light : scene.lights) {
        h_lights.push_back({lt(light), cv(light.color), light.energy, cv(light.position), cv(light.direction), light.size, light.size_y, light.spot_angle, light.spot_blend});
    }

    float* d_framebuffer = nullptr;
    DTriangle* d_triangles = nullptr;
    DMaterial* d_materials = nullptr;
    DLight* d_lights = nullptr;
    const std::size_t framebuffer_bytes = framebuffer.size() * sizeof(float);

    bool ok = cudaMalloc(reinterpret_cast<void**>(&d_framebuffer), framebuffer_bytes) == cudaSuccess;
    ok = ok && upload_vector(h_triangles, &d_triangles);
    ok = ok && upload_vector(h_materials, &d_materials);
    ok = ok && upload_vector(h_lights, &d_lights);
    if (!ok) {
        cudaFree(d_framebuffer);
        cudaFree(d_triangles);
        cudaFree(d_materials);
        cudaFree(d_lights);
        stats = "SuperX CUDA allocation failed, falling back to CPU";
        return render_cpu(scene, settings, cancelled, framebuffer, stats);
    }

    DCamera camera{cv(scene.camera.origin), cv(scene.camera.forward), cv(scene.camera.right), cv(scene.camera.up), scene.camera.fov_y, scene.camera.shift_x, scene.camera.shift_y};
    dim3 block(16, 16);
    dim3 grid((width + block.x - 1) / block.x, (height + block.y - 1) / block.y);
    render_kernel<<<grid, block>>>(
        d_framebuffer,
        width,
        height,
        std::max(settings.samples, 1),
        camera,
        d_triangles,
        static_cast<int>(h_triangles.size()),
        d_materials,
        static_cast<int>(h_materials.size()),
        d_lights,
        static_cast<int>(h_lights.size()),
        cv(scene.world_color));

    ok = cudaGetLastError() == cudaSuccess && cudaDeviceSynchronize() == cudaSuccess;
    if (ok) {
        ok = cudaMemcpy(framebuffer.data(), d_framebuffer, framebuffer_bytes, cudaMemcpyDeviceToHost) == cudaSuccess;
    }

    cudaFree(d_framebuffer);
    cudaFree(d_triangles);
    cudaFree(d_materials);
    cudaFree(d_lights);

    if (!ok) {
        stats = "SuperX CUDA launch failed, falling back to CPU";
        return render_cpu(scene, settings, cancelled, framebuffer, stats);
    }

    stats = "SuperX CUDA rendered native frame";
    return 0;
}

}  // namespace superx

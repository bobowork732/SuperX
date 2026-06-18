from __future__ import annotations

import math
import random
from dataclasses import dataclass, field
from typing import Callable, List, Optional, Sequence, Tuple

from .denoiser import apply_glow, denoise_pixels


EPSILON = 1.0e-4


@dataclass
class Vec3:
    x: float
    y: float
    z: float

    def __add__(self, other: "Vec3") -> "Vec3":
        return Vec3(self.x + other.x, self.y + other.y, self.z + other.z)

    def __sub__(self, other: "Vec3") -> "Vec3":
        return Vec3(self.x - other.x, self.y - other.y, self.z - other.z)

    def __neg__(self) -> "Vec3":
        return Vec3(-self.x, -self.y, -self.z)

    def __mul__(self, other) -> "Vec3":
        if isinstance(other, Vec3):
            return Vec3(self.x * other.x, self.y * other.y, self.z * other.z)
        return Vec3(self.x * other, self.y * other, self.z * other)

    __rmul__ = __mul__

    def __truediv__(self, value: float) -> "Vec3":
        return Vec3(self.x / value, self.y / value, self.z / value)

    def dot(self, other: "Vec3") -> float:
        return self.x * other.x + self.y * other.y + self.z * other.z

    def cross(self, other: "Vec3") -> "Vec3":
        return Vec3(
            self.y * other.z - self.z * other.y,
            self.z * other.x - self.x * other.z,
            self.x * other.y - self.y * other.x,
        )

    def length(self) -> float:
        return math.sqrt(self.dot(self))

    def normalized(self) -> "Vec3":
        length = self.length()
        if length <= 0.0:
            return Vec3(0.0, 0.0, 0.0)
        return self / length

    def clamp(self, lo: float = 0.0, hi: float = 1.0) -> "Vec3":
        return Vec3(
            min(max(self.x, lo), hi),
            min(max(self.y, lo), hi),
            min(max(self.z, lo), hi),
        )

    def max_component(self) -> float:
        return max(self.x, self.y, self.z)


BLACK = Vec3(0.0, 0.0, 0.0)
WHITE = Vec3(1.0, 1.0, 1.0)


@dataclass
class Texture:
    name: str
    width: int
    height: int
    channels: int
    pixels: Sequence[float]
    color_space: str = "sRGB"

    def sample(self, uv: Tuple[float, float], linearize: bool = True) -> Vec3:
        if self.width <= 0 or self.height <= 0 or not self.pixels:
            return WHITE
        u = uv[0] % 1.0
        v = uv[1] % 1.0
        x = min(max(int(u * self.width), 0), self.width - 1)
        y = min(max(int((1.0 - v) * self.height), 0), self.height - 1)
        idx = (y * self.width + x) * self.channels
        r = float(self.pixels[idx]) if idx < len(self.pixels) else 1.0
        g = float(self.pixels[idx + 1]) if idx + 1 < len(self.pixels) else r
        b = float(self.pixels[idx + 2]) if idx + 2 < len(self.pixels) else r
        if linearize and self.color_space.lower() in {"srgb", "srgba"}:
            r, g, b = srgb_to_linear(r), srgb_to_linear(g), srgb_to_linear(b)
        return Vec3(r, g, b)


@dataclass
class Material:
    name: str = "SuperX Material"
    base_color: Vec3 = field(default_factory=lambda: Vec3(0.8, 0.8, 0.8))
    metallic: float = 0.0
    roughness: float = 0.5
    alpha: float = 1.0
    alpha_threshold: float = 0.01
    emission_color: Vec3 = field(default_factory=lambda: BLACK)
    emission_strength: float = 0.0
    glow_radius: float = 3.0
    transmission: float = 0.0
    ior: float = 1.45
    glass_roughness: float = 0.02
    absorption_color: Vec3 = field(default_factory=lambda: WHITE)
    absorption_distance: float = 5.0
    transparent_shadows: bool = True
    sss_weight: float = 0.0
    sss_scale: float = 1.0
    sss_radius: Vec3 = field(default_factory=lambda: Vec3(1.0, 0.2, 0.1))
    sss_color: Vec3 = field(default_factory=lambda: Vec3(1.0, 0.8, 0.65))
    normal_strength: float = 1.0
    base_color_texture: Optional[int] = None
    normal_texture: Optional[int] = None


@dataclass
class Triangle:
    v0: Vec3
    v1: Vec3
    v2: Vec3
    n0: Vec3
    n1: Vec3
    n2: Vec3
    uv0: Tuple[float, float] = (0.0, 0.0)
    uv1: Tuple[float, float] = (0.0, 0.0)
    uv2: Tuple[float, float] = (0.0, 0.0)
    material_index: int = 0
    motion: Vec3 = field(default_factory=lambda: BLACK)

    def face_normal(self) -> Vec3:
        return (self.v1 - self.v0).cross(self.v2 - self.v0).normalized()


@dataclass
class Light:
    type: str
    color: Vec3 = field(default_factory=lambda: WHITE)
    energy: float = 10.0
    position: Vec3 = field(default_factory=lambda: Vec3(0.0, 0.0, 0.0))
    direction: Vec3 = field(default_factory=lambda: Vec3(0.0, 0.0, -1.0))
    size: float = 1.0
    size_y: float = 1.0
    spot_angle: float = math.radians(45.0)
    spot_blend: float = 0.15
    samples: int = 1
    softness: float = 1.0
    visible: bool = True
    diffuse: bool = True
    glossy: bool = True


@dataclass
class Camera:
    origin: Vec3
    forward: Vec3
    right: Vec3
    up: Vec3
    fov_y: float
    shift_x: float = 0.0
    shift_y: float = 0.0
    clip_start: float = 0.1
    clip_end: float = 1000.0
    aperture_radius: float = 0.0
    focus_distance: float = 10.0
    previous_origin: Optional[Vec3] = None
    next_origin: Optional[Vec3] = None


@dataclass
class SceneData:
    camera: Optional[Camera] = None
    triangles: List[Triangle] = field(default_factory=list)
    materials: List[Material] = field(default_factory=lambda: [Material()])
    textures: List[Texture] = field(default_factory=list)
    lights: List[Light] = field(default_factory=list)
    world_color: Vec3 = field(default_factory=lambda: Vec3(0.02, 0.025, 0.03))


@dataclass
class RenderSettings:
    width: int
    height: int
    samples: int
    max_bounces: int
    seed: int
    pixel_filter_width: float = 1.0
    denoise: bool = False
    denoise_strength: float = 0.55
    denoise_passes: int = 4
    glow: bool = False
    glow_strength: float = 0.25
    glow_radius: int = 3
    transparent_bounces: int = 8
    motion_blur: bool = False
    shutter_open: float = -0.25
    shutter_close: float = 0.25
    shutter_samples: int = 1


@dataclass
class Ray:
    origin: Vec3
    direction: Vec3


@dataclass
class Hit:
    t: float
    triangle: Triangle
    u: float
    v: float

    @property
    def w(self) -> float:
        return 1.0 - self.u - self.v

    def point(self, ray: Ray) -> Vec3:
        return ray.origin + ray.direction * self.t

    def normal(self) -> Vec3:
        n = self.triangle.n0 * self.w + self.triangle.n1 * self.u + self.triangle.n2 * self.v
        if n.length() <= 0.0:
            n = self.triangle.face_normal()
        return n.normalized()

    def uv(self) -> Tuple[float, float]:
        tri = self.triangle
        return (
            tri.uv0[0] * self.w + tri.uv1[0] * self.u + tri.uv2[0] * self.v,
            tri.uv0[1] * self.w + tri.uv1[1] * self.u + tri.uv2[1] * self.v,
        )


def srgb_to_linear(value: float) -> float:
    value = max(value, 0.0)
    if value <= 0.04045:
        return value / 12.92
    return ((value + 0.055) / 1.055) ** 2.4


def _intersect_triangle(ray: Ray, tri: Triangle, max_t: float) -> Optional[Hit]:
    e1 = tri.v1 - tri.v0
    e2 = tri.v2 - tri.v0
    p = ray.direction.cross(e2)
    det = e1.dot(p)
    if -EPSILON < det < EPSILON:
        return None
    inv_det = 1.0 / det
    tvec = ray.origin - tri.v0
    u = tvec.dot(p) * inv_det
    if u < 0.0 or u > 1.0:
        return None
    q = tvec.cross(e1)
    v = ray.direction.dot(q) * inv_det
    if v < 0.0 or u + v > 1.0:
        return None
    t = e2.dot(q) * inv_det
    if t <= EPSILON or t >= max_t:
        return None
    return Hit(t=t, triangle=tri, u=u, v=v)


def intersect_scene(scene: SceneData, ray: Ray, max_t: float = float("inf")) -> Optional[Hit]:
    best: Optional[Hit] = None
    best_t = max_t
    for tri in scene.triangles:
        hit = _intersect_triangle(ray, tri, best_t)
        if hit:
            best = hit
            best_t = hit.t
    return best


def material_color(scene: SceneData, material: Material, hit: Hit) -> Vec3:
    color = material.base_color
    if material.base_color_texture is not None and 0 <= material.base_color_texture < len(scene.textures):
        color = color * scene.textures[material.base_color_texture].sample(hit.uv())
    return color


def _tangent_space_normal(scene: SceneData, material: Material, hit: Hit, normal: Vec3) -> Vec3:
    if material.normal_texture is None or material.normal_texture < 0 or material.normal_texture >= len(scene.textures):
        return normal
    tri = hit.triangle
    edge1 = tri.v1 - tri.v0
    edge2 = tri.v2 - tri.v0
    duv1 = (tri.uv1[0] - tri.uv0[0], tri.uv1[1] - tri.uv0[1])
    duv2 = (tri.uv2[0] - tri.uv0[0], tri.uv2[1] - tri.uv0[1])
    denom = duv1[0] * duv2[1] - duv2[0] * duv1[1]
    if abs(denom) < EPSILON:
        tangent = normal.cross(Vec3(0.0, 0.0, 1.0))
        if tangent.length() <= EPSILON:
            tangent = normal.cross(Vec3(1.0, 0.0, 0.0))
        tangent = tangent.normalized()
    else:
        f = 1.0 / denom
        tangent = (edge1 * duv2[1] - edge2 * duv1[1]) * f
        tangent = tangent.normalized()
    bitangent = normal.cross(tangent).normalized()
    tex = scene.textures[material.normal_texture].sample(hit.uv(), linearize=False)
    mapped = Vec3(tex.x * 2.0 - 1.0, tex.y * 2.0 - 1.0, tex.z * 2.0 - 1.0)
    strength = max(0.0, material.normal_strength)
    bumped = (tangent * mapped.x * strength + bitangent * mapped.y * strength + normal * mapped.z).normalized()
    return bumped if bumped.length() > 0.0 else normal


def _is_shadowed(scene: SceneData, origin: Vec3, direction: Vec3, max_t: float) -> bool:
    return intersect_scene(scene, Ray(origin + direction * EPSILON, direction), max_t=max_t) is not None


def _spot_factor(light: Light, direction_to_light: Vec3) -> float:
    spot_axis = light.direction.normalized()
    from_light_to_point = -direction_to_light
    cos_angle = spot_axis.dot(from_light_to_point)
    inner = math.cos(light.spot_angle * max(0.0, 1.0 - light.spot_blend) * 0.5)
    outer = math.cos(light.spot_angle * 0.5)
    if cos_angle <= outer:
        return 0.0
    if cos_angle >= inner:
        return 1.0
    return (cos_angle - outer) / max(inner - outer, EPSILON)


def direct_lighting(scene: SceneData, point: Vec3, normal: Vec3, base_color: Vec3, material: Material) -> Vec3:
    total = BLACK
    sss_boost = material.sss_color * (material.sss_weight * 0.35 * max(material.sss_scale, 0.0))
    for light in scene.lights:
        if not light.diffuse:
            continue
        kind = light.type.upper()
        if kind == "SUN":
            wi = (-light.direction.normalized()).normalized()
            n_dot_l = max(normal.dot(wi), 0.0)
            if n_dot_l > 0.0 and not _is_shadowed(scene, point, wi, 1.0e12):
                total += (base_color + sss_boost) * light.color * (light.energy * n_dot_l)
            continue

        to_light = light.position - point
        distance = max(to_light.length(), EPSILON)
        wi = to_light / distance
        n_dot_l = max(normal.dot(wi), 0.0)
        if n_dot_l <= 0.0 or _is_shadowed(scene, point, wi, distance - EPSILON):
            continue

        area_scale = max(light.size * light.size_y * light.softness, EPSILON) if kind == "AREA" else 1.0
        spot = _spot_factor(light, wi) if kind == "SPOT" else 1.0
        attenuation = 1.0 / max(distance * distance, EPSILON)
        total += (base_color + sss_boost) * light.color * (light.energy * area_scale * spot * attenuation * n_dot_l)
    return total


def _cosine_hemisphere(normal: Vec3, rng: random.Random) -> Vec3:
    r1 = rng.random()
    r2 = rng.random()
    phi = 2.0 * math.pi * r1
    radius = math.sqrt(r2)
    x = math.cos(phi) * radius
    y = math.sin(phi) * radius
    z = math.sqrt(max(0.0, 1.0 - r2))

    up = Vec3(0.0, 0.0, 1.0) if abs(normal.z) < 0.999 else Vec3(1.0, 0.0, 0.0)
    tangent = up.cross(normal).normalized()
    bitangent = normal.cross(tangent).normalized()
    return (tangent * x + bitangent * y + normal * z).normalized()


def _reflect(direction: Vec3, normal: Vec3) -> Vec3:
    return (direction - normal * (2.0 * direction.dot(normal))).normalized()


def _refract(direction: Vec3, normal: Vec3, ior: float) -> Optional[Vec3]:
    cosi = max(-1.0, min(1.0, direction.dot(normal)))
    etai = 1.0
    etat = max(ior, 1.0001)
    n = normal
    if cosi >= 0.0:
        etai, etat = etat, etai
        n = -normal
    else:
        cosi = -cosi
    eta = etai / etat
    k = 1.0 - eta * eta * (1.0 - cosi * cosi)
    if k < 0.0:
        return None
    return (direction * eta + n * (eta * cosi - math.sqrt(k))).normalized()


def trace_ray(scene: SceneData, ray: Ray, rng: random.Random, settings: RenderSettings) -> Vec3:
    radiance = BLACK
    throughput = WHITE
    current = ray
    transparent_count = 0

    for bounce in range(max(1, settings.max_bounces)):
        hit = intersect_scene(scene, current)
        if hit is None:
            radiance += throughput * scene.world_color
            break

        mat_index = max(0, min(hit.triangle.material_index, len(scene.materials) - 1))
        material = scene.materials[mat_index]
        point = hit.point(current)
        normal = hit.normal()
        if normal.dot(current.direction) > 0.0:
            normal = -normal
        normal = _tangent_space_normal(scene, material, hit, normal)

        base = material_color(scene, material, hit)
        alpha = max(0.0, min(material.alpha, 1.0))
        if alpha <= material.alpha_threshold or (alpha < 1.0 and rng.random() > alpha):
            transparent_count += 1
            if transparent_count > settings.transparent_bounces:
                break
            current = Ray(point + current.direction * EPSILON, current.direction)
            continue

        if material.emission_strength > 0.0:
            radiance += throughput * material.emission_color * material.emission_strength

        radiance += throughput * direct_lighting(scene, point + normal * EPSILON, normal, base, material)

        if bounce == settings.max_bounces - 1:
            break

        if material.transmission > 0.0 and rng.random() < material.transmission:
            refracted = _refract(current.direction, normal, material.ior)
            next_dir = refracted if refracted else _reflect(current.direction, normal)
            if material.glass_roughness > 0.0:
                next_dir = (next_dir * (1.0 - material.glass_roughness) + _cosine_hemisphere(normal, rng) * material.glass_roughness).normalized()
            absorption = material.absorption_color * math.exp(-hit.t / max(material.absorption_distance, EPSILON))
            throughput = throughput * absorption
        else:
            next_dir = _cosine_hemisphere(normal, rng)
            rough_mix = max(0.04, min(material.roughness, 1.0))
            metallic = max(0.0, min(material.metallic, 1.0))
            if metallic > 0.0 and rng.random() < metallic:
                reflected = _reflect(current.direction, normal)
                next_dir = (reflected * (1.0 - rough_mix) + next_dir * rough_mix).normalized()
            throughput = throughput * base

        current = Ray(point + next_dir * EPSILON, next_dir)

        if bounce >= 3:
            keep = min(max(throughput.x, throughput.y, throughput.z), 0.95)
            if rng.random() > keep:
                break
            throughput = throughput / max(keep, EPSILON)

    return radiance


def _camera_at_shutter(camera: Camera, shutter_t: float) -> Camera:
    if camera.previous_origin is None or camera.next_origin is None:
        return camera
    t = max(0.0, min(1.0, shutter_t + 0.5))
    origin = camera.previous_origin * (1.0 - t) + camera.next_origin * t
    return Camera(
        origin=origin,
        forward=camera.forward,
        right=camera.right,
        up=camera.up,
        fov_y=camera.fov_y,
        shift_x=camera.shift_x,
        shift_y=camera.shift_y,
        clip_start=camera.clip_start,
        clip_end=camera.clip_end,
        aperture_radius=camera.aperture_radius,
        focus_distance=camera.focus_distance,
        previous_origin=camera.previous_origin,
        next_origin=camera.next_origin,
    )


def generate_camera_ray(camera: Camera, width: int, height: int, x: float, y: float, rng: Optional[random.Random] = None) -> Ray:
    aspect = width / max(height, 1)
    half_y = math.tan(camera.fov_y * 0.5)
    half_x = half_y * aspect
    px = (2.0 * x / max(width, 1) - 1.0 + camera.shift_x * 2.0) * half_x
    py = (1.0 - 2.0 * y / max(height, 1) + camera.shift_y * 2.0) * half_y
    direction = (camera.forward + camera.right * px + camera.up * py).normalized()
    origin = camera.origin

    if rng and camera.aperture_radius > 0.0:
        r = math.sqrt(rng.random()) * camera.aperture_radius
        theta = rng.random() * math.tau
        lens_offset = camera.right * (math.cos(theta) * r) + camera.up * (math.sin(theta) * r)
        focus_point = origin + direction * max(camera.focus_distance, EPSILON)
        origin = origin + lens_offset
        direction = (focus_point - origin).normalized()
    return Ray(origin, direction)


def render_scene(
    scene: SceneData,
    settings: RenderSettings,
    progress: Optional[Callable[[float], None]] = None,
    cancelled: Optional[Callable[[], bool]] = None,
    sample_offset: int = 0,
    sample_count: Optional[int] = None,
) -> List[List[float]]:
    width = max(1, int(settings.width))
    height = max(1, int(settings.height))
    samples = max(1, int(sample_count if sample_count is not None else settings.samples))
    pixels: List[List[float]] = [[0.0, 0.0, 0.0, 1.0] for _ in range(width * height)]

    if scene.camera is None:
        return render_preview(width, height)

    filter_width = max(0.1, float(settings.pixel_filter_width))
    shutter_samples = max(1, int(settings.shutter_samples if settings.motion_blur else 1))

    for y in range(height):
        if cancelled and cancelled():
            break
        for x in range(width):
            color = BLACK
            for sample in range(samples):
                global_sample = sample_offset + sample
                pixel_seed = settings.seed ^ (x * 73856093) ^ (y * 19349663) ^ (global_sample * 83492791)
                rng = random.Random(pixel_seed)
                jitter_x = (rng.random() - 0.5) * filter_width + 0.5
                jitter_y = (rng.random() - 0.5) * filter_width + 0.5
                shutter_color = BLACK
                for shutter_i in range(shutter_samples):
                    shutter_t = 0.0
                    if settings.motion_blur:
                        st = (shutter_i + rng.random()) / shutter_samples
                        shutter_t = settings.shutter_open * (1.0 - st) + settings.shutter_close * st
                    camera = _camera_at_shutter(scene.camera, shutter_t)
                    ray = generate_camera_ray(camera, width, height, x + jitter_x, y + jitter_y, rng)
                    shutter_color += trace_ray(scene, ray, rng, settings)
                color += shutter_color / shutter_samples
            color = color / samples
            pixels[y * width + x] = [color.x, color.y, color.z, 1.0]
        if progress:
            progress((y + 1) / height)

    if settings.denoise:
        pixels = denoise_pixels(pixels, width, height, settings.denoise_strength, settings.denoise_passes)
    if settings.glow:
        pixels = apply_glow(pixels, width, height, settings.glow_strength, settings.glow_radius)
    return pixels


def render_preview(width: int, height: int) -> List[List[float]]:
    pixels: List[List[float]] = []
    for y in range(height):
        v = y / max(height - 1, 1)
        for x in range(width):
            u = x / max(width - 1, 1)
            pixels.append([0.05 + 0.25 * u, 0.10 + 0.45 * v, 0.18 + 0.20 * (1.0 - u), 1.0])
    return pixels


def accumulate_pixels(accum: Optional[List[List[float]]], batch: Sequence[Sequence[float]], previous_samples: int, batch_samples: int) -> List[List[float]]:
    if accum is None:
        return [[float(px[0]), float(px[1]), float(px[2]), float(px[3]) if len(px) > 3 else 1.0] for px in batch]
    total = max(previous_samples + batch_samples, 1)
    prev_weight = previous_samples / total
    batch_weight = batch_samples / total
    out: List[List[float]] = []
    for a, b in zip(accum, batch):
        out.append([
            a[0] * prev_weight + float(b[0]) * batch_weight,
            a[1] * prev_weight + float(b[1]) * batch_weight,
            a[2] * prev_weight + float(b[2]) * batch_weight,
            1.0,
        ])
    return out


def to_blender_rect(top_down_pixels: Sequence[Sequence[float]], width: int, height: int) -> List[List[float]]:
    rect: List[List[float]] = []
    for y in range(height - 1, -1, -1):
        row_offset = y * width
        for x in range(width):
            px = top_down_pixels[row_offset + x]
            rect.append([float(px[0]), float(px[1]), float(px[2]), float(px[3]) if len(px) > 3 else 1.0])
    return rect

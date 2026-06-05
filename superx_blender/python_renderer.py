from __future__ import annotations

import math
import random
from dataclasses import dataclass, field
from typing import Callable, List, Optional, Sequence, Tuple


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

    def to_rgb(self) -> List[float]:
        return [self.x, self.y, self.z]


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

    def sample(self, uv: Tuple[float, float]) -> Vec3:
        if self.width <= 0 or self.height <= 0 or not self.pixels:
            return WHITE
        u = uv[0] % 1.0
        v = uv[1] % 1.0
        x = min(max(int(u * self.width), 0), self.width - 1)
        y = min(max(int(v * self.height), 0), self.height - 1)
        idx = (y * self.width + x) * self.channels
        r = float(self.pixels[idx]) if idx < len(self.pixels) else 1.0
        g = float(self.pixels[idx + 1]) if idx + 1 < len(self.pixels) else r
        b = float(self.pixels[idx + 2]) if idx + 2 < len(self.pixels) else r
        if self.color_space.lower() in {"srgb", "srgba"}:
            r, g, b = srgb_to_linear(r), srgb_to_linear(g), srgb_to_linear(b)
        return Vec3(r, g, b)


@dataclass
class Material:
    name: str = "SuperX Material"
    base_color: Vec3 = field(default_factory=lambda: Vec3(0.8, 0.8, 0.8))
    metallic: float = 0.0
    roughness: float = 0.5
    alpha: float = 1.0
    emission_color: Vec3 = field(default_factory=lambda: BLACK)
    emission_strength: float = 0.0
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


@dataclass
class Camera:
    origin: Vec3
    forward: Vec3
    right: Vec3
    up: Vec3
    fov_y: float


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


def _is_shadowed(scene: SceneData, origin: Vec3, direction: Vec3, max_t: float) -> bool:
    return intersect_scene(scene, Ray(origin + direction * EPSILON, direction), max_t=max_t) is not None


def _spot_factor(light: Light, direction_to_light: Vec3) -> float:
    spot_axis = light.direction.normalized()
    from_light_to_point = direction_to_light * -1.0
    cos_angle = spot_axis.dot(from_light_to_point)
    inner = math.cos(light.spot_angle * max(0.0, 1.0 - light.spot_blend) * 0.5)
    outer = math.cos(light.spot_angle * 0.5)
    if cos_angle <= outer:
        return 0.0
    if cos_angle >= inner:
        return 1.0
    return (cos_angle - outer) / max(inner - outer, EPSILON)


def direct_lighting(scene: SceneData, point: Vec3, normal: Vec3, base_color: Vec3) -> Vec3:
    total = BLACK
    for light in scene.lights:
        kind = light.type.upper()
        if kind == "SUN":
            wi = (light.direction.normalized() * -1.0).normalized()
            n_dot_l = max(normal.dot(wi), 0.0)
            if n_dot_l > 0.0 and not _is_shadowed(scene, point, wi, 1.0e12):
                total += base_color * light.color * (light.energy * n_dot_l)
            continue

        to_light = light.position - point
        distance = max(to_light.length(), EPSILON)
        wi = to_light / distance
        n_dot_l = max(normal.dot(wi), 0.0)
        if n_dot_l <= 0.0 or _is_shadowed(scene, point, wi, distance - EPSILON):
            continue

        area_scale = 1.0
        if kind == "AREA":
            area_scale = max(light.size * light.size_y, EPSILON)

        spot = _spot_factor(light, wi) if kind == "SPOT" else 1.0
        attenuation = 1.0 / max(distance * distance, EPSILON)
        total += base_color * light.color * (light.energy * area_scale * spot * attenuation * n_dot_l)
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


def trace_ray(scene: SceneData, ray: Ray, rng: random.Random, max_bounces: int) -> Vec3:
    radiance = BLACK
    throughput = WHITE
    current = ray

    for bounce in range(max_bounces):
        hit = intersect_scene(scene, current)
        if hit is None:
            radiance += throughput * scene.world_color
            break

        mat_index = max(0, min(hit.triangle.material_index, len(scene.materials) - 1))
        material = scene.materials[mat_index]
        point = hit.point(current)
        normal = hit.normal()
        if normal.dot(current.direction) > 0.0:
            normal = normal * -1.0

        base = material_color(scene, material, hit)
        if material.alpha < 1.0 and rng.random() > material.alpha:
            current = Ray(point + current.direction * EPSILON, current.direction)
            continue

        if material.emission_strength > 0.0:
            radiance += throughput * material.emission_color * material.emission_strength

        radiance += throughput * direct_lighting(scene, point + normal * EPSILON, normal, base)

        if bounce == max_bounces - 1:
            break

        next_dir = _cosine_hemisphere(normal, rng)
        rough_mix = max(0.04, min(material.roughness, 1.0))
        metallic = max(0.0, min(material.metallic, 1.0))
        if metallic > 0.0 and rng.random() < metallic:
            reflected = current.direction - normal * (2.0 * current.direction.dot(normal))
            next_dir = (reflected * (1.0 - rough_mix) + next_dir * rough_mix).normalized()

        throughput = throughput * base
        current = Ray(point + next_dir * EPSILON, next_dir)

        if bounce >= 3:
            keep = min(max(throughput.x, throughput.y, throughput.z), 0.95)
            if rng.random() > keep:
                break
            throughput = throughput / max(keep, EPSILON)

    return radiance


def generate_camera_ray(camera: Camera, width: int, height: int, x: float, y: float) -> Ray:
    aspect = width / max(height, 1)
    half_y = math.tan(camera.fov_y * 0.5)
    half_x = half_y * aspect
    px = (2.0 * x / max(width, 1) - 1.0) * half_x
    py = (1.0 - 2.0 * y / max(height, 1)) * half_y
    direction = (camera.forward + camera.right * px + camera.up * py).normalized()
    return Ray(camera.origin, direction)


def render_scene(
    scene: SceneData,
    settings: RenderSettings,
    progress: Optional[Callable[[float], None]] = None,
    cancelled: Optional[Callable[[], bool]] = None,
) -> List[List[float]]:
    width = max(1, int(settings.width))
    height = max(1, int(settings.height))
    samples = max(1, int(settings.samples))
    max_bounces = max(1, int(settings.max_bounces))
    rng = random.Random(settings.seed)
    pixels: List[List[float]] = [[0.0, 0.0, 0.0, 1.0] for _ in range(width * height)]

    if scene.camera is None:
        return render_preview(width, height)

    for y in range(height):
        if cancelled and cancelled():
            break
        for x in range(width):
            color = BLACK
            pixel_rng = random.Random(rng.randint(0, 2**31 - 1) ^ (x * 73856093) ^ (y * 19349663))
            for _ in range(samples):
                ray = generate_camera_ray(
                    scene.camera,
                    width,
                    height,
                    x + pixel_rng.random(),
                    y + pixel_rng.random(),
                )
                color += trace_ray(scene, ray, pixel_rng, max_bounces)
            color = color / samples
            pixels[y * width + x] = [color.x, color.y, color.z, 1.0]
        if progress:
            progress((y + 1) / height)
    return pixels


def render_preview(width: int, height: int) -> List[List[float]]:
    pixels: List[List[float]] = []
    for y in range(height):
        v = y / max(height - 1, 1)
        for x in range(width):
            u = x / max(width - 1, 1)
            pixels.append([0.05 + 0.25 * u, 0.10 + 0.45 * v, 0.18 + 0.20 * (1.0 - u), 1.0])
    return pixels


def to_blender_rect(top_down_pixels: Sequence[Sequence[float]], width: int, height: int) -> List[List[float]]:
    rect: List[List[float]] = []
    for y in range(height - 1, -1, -1):
        row_offset = y * width
        for x in range(width):
            px = top_down_pixels[row_offset + x]
            rect.append([float(px[0]), float(px[1]), float(px[2]), float(px[3]) if len(px) > 3 else 1.0])
    return rect

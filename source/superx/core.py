from __future__ import annotations

from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any
import json
import math

Vec3 = tuple[float, float, float]


def _add(a: Vec3, b: Vec3) -> Vec3:
    return (a[0] + b[0], a[1] + b[1], a[2] + b[2])


def _mul(a: Vec3, s: float) -> Vec3:
    return (a[0] * s, a[1] * s, a[2] * s)


@dataclass
class Transform:
    location: Vec3 = (0.0, 0.0, 0.0)
    rotation_euler: Vec3 = (0.0, 0.0, 0.0)
    scale: Vec3 = (1.0, 1.0, 1.0)

    def translate(self, delta: Vec3) -> None:
        self.location = _add(self.location, delta)

    def rotate(self, delta_euler: Vec3) -> None:
        self.rotation_euler = _add(self.rotation_euler, delta_euler)

    def rescale(self, delta_scale: Vec3) -> None:
        self.scale = (
            self.scale[0] * delta_scale[0],
            self.scale[1] * delta_scale[1],
            self.scale[2] * delta_scale[2],
        )


@dataclass
class Material:
    name: str
    albedo: Vec3 = (1.0, 1.0, 1.0)
    roughness: float = 0.5
    metallic: float = 0.0
    texture_path: str | None = None


@dataclass
class MeshObject:
    name: str
    vertices: list[Vec3]
    indices: list[tuple[int, int, int]]
    transform: Transform = field(default_factory=Transform)
    material: Material = field(default_factory=lambda: Material(name="Default"))


@dataclass
class PointLight:
    color: Vec3 = (1.0, 1.0, 1.0)
    intensity: float = 8.0
    position: Vec3 = (0.0, 2.0, 0.0)


@dataclass
class SpotLight:
    color: Vec3 = (1.0, 1.0, 1.0)
    intensity: float = 12.0
    position: Vec3 = (0.0, 4.0, 0.0)
    direction: Vec3 = (0.0, -1.0, 0.0)
    angle_degrees: float = 35.0


@dataclass
class SunLight:
    color: Vec3 = (1.0, 0.98, 0.92)
    intensity: float = 2.0
    direction: Vec3 = (-0.5, -1.0, -0.25)


@dataclass
class AreaLight:
    color: Vec3 = (1.0, 1.0, 1.0)
    intensity: float = 15.0
    position: Vec3 = (0.0, 3.0, 0.0)
    size: Vec3 = (1.0, 1.0, 0.1)


@dataclass
class Camera:
    transform: Transform = field(default_factory=lambda: Transform(location=(0.0, 1.0, 5.0)))
    fov_degrees: float = 60.0

    def move(self, delta: Vec3) -> None:
        self.transform.translate(delta)


@dataclass
class CameraShot:
    name: str
    frame_start: int
    frame_end: int
    camera_transform: Transform


@dataclass
class Timeline:
    start_frame: int = 1
    end_frame: int = 240
    fps: int = 24
    shots: list[CameraShot] = field(default_factory=list)

    def add_shot(self, shot: CameraShot) -> None:
        self.shots.append(shot)


@dataclass
class Keyframe:
    frame: int
    transform: Transform


@dataclass
class ObjectAnimation:
    object_name: str
    keyframes: list[Keyframe] = field(default_factory=list)

    def add_keyframe(self, frame: int, transform: Transform) -> None:
        self.keyframes.append(Keyframe(frame=frame, transform=transform))


@dataclass
class Scene:
    name: str
    camera: Camera = field(default_factory=Camera)
    timeline: Timeline = field(default_factory=Timeline)
    objects: list[MeshObject] = field(default_factory=list)
    animations: list[ObjectAnimation] = field(default_factory=list)
    point_lights: list[PointLight] = field(default_factory=list)
    spot_lights: list[SpotLight] = field(default_factory=list)
    sun_lights: list[SunLight] = field(default_factory=list)
    area_lights: list[AreaLight] = field(default_factory=list)

    def add_object(self, obj: MeshObject) -> None:
        self.objects.append(obj)

    def add_animation(self, animation: ObjectAnimation) -> None:
        self.animations.append(animation)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    def save(self, path: str | Path) -> None:
        Path(path).write_text(json.dumps(self.to_dict(), indent=2), encoding="utf-8")

    @classmethod
    def load(cls, path: str | Path) -> "Scene":
        payload = json.loads(Path(path).read_text(encoding="utf-8"))
        return cls.from_dict(payload)

    @staticmethod
    def _as_vec3(value: Any, default: Vec3) -> Vec3:
        if isinstance(value, (list, tuple)) and len(value) == 3:
            return (float(value[0]), float(value[1]), float(value[2]))
        return default

    @classmethod
    def _transform_from_dict(cls, payload: dict[str, Any] | None) -> Transform:
        payload = payload or {}
        return Transform(
            location=cls._as_vec3(payload.get("location"), (0.0, 0.0, 0.0)),
            rotation_euler=cls._as_vec3(payload.get("rotation_euler"), (0.0, 0.0, 0.0)),
            scale=cls._as_vec3(payload.get("scale"), (1.0, 1.0, 1.0)),
        )

    @classmethod
    def _material_from_dict(cls, payload: dict[str, Any] | None) -> Material:
        payload = payload or {}
        return Material(
            name=str(payload.get("name", "Default")),
            albedo=cls._as_vec3(payload.get("albedo"), (1.0, 1.0, 1.0)),
            roughness=float(payload.get("roughness", 0.5)),
            metallic=float(payload.get("metallic", 0.0)),
            texture_path=payload.get("texture_path"),
        )

    @classmethod
    def _mesh_object_from_dict(cls, payload: dict[str, Any]) -> MeshObject:
        vertices = [cls._as_vec3(v, (0.0, 0.0, 0.0)) for v in payload.get("vertices", [])]
        indices = [tuple(int(i) for i in tri[:3]) for tri in payload.get("indices", []) if len(tri) >= 3]
        return MeshObject(
            name=str(payload.get("name", "Object")),
            vertices=vertices,
            indices=indices,
            transform=cls._transform_from_dict(payload.get("transform")),
            material=cls._material_from_dict(payload.get("material")),
        )

    @classmethod
    def _camera_shot_from_dict(cls, payload: dict[str, Any]) -> CameraShot:
        return CameraShot(
            name=str(payload.get("name", "Shot")),
            frame_start=int(payload.get("frame_start", 1)),
            frame_end=int(payload.get("frame_end", 1)),
            camera_transform=cls._transform_from_dict(payload.get("camera_transform")),
        )

    @classmethod
    def _timeline_from_dict(cls, payload: dict[str, Any] | None) -> Timeline:
        payload = payload or {}
        timeline = Timeline(
            start_frame=int(payload.get("start_frame", 1)),
            end_frame=int(payload.get("end_frame", 240)),
            fps=int(payload.get("fps", 24)),
        )
        timeline.shots = [cls._camera_shot_from_dict(shot) for shot in payload.get("shots", [])]
        return timeline

    @classmethod
    def _object_animation_from_dict(cls, payload: dict[str, Any]) -> ObjectAnimation:
        animation = ObjectAnimation(object_name=str(payload.get("object_name", "Object")))
        animation.keyframes = [
            Keyframe(
                frame=int(keyframe.get("frame", 1)),
                transform=cls._transform_from_dict(keyframe.get("transform")),
            )
            for keyframe in payload.get("keyframes", [])
        ]
        return animation

    @classmethod
    def _point_light_from_dict(cls, payload: dict[str, Any]) -> PointLight:
        return PointLight(
            color=cls._as_vec3(payload.get("color"), (1.0, 1.0, 1.0)),
            intensity=float(payload.get("intensity", 8.0)),
            position=cls._as_vec3(payload.get("position"), (0.0, 2.0, 0.0)),
        )

    @classmethod
    def _spot_light_from_dict(cls, payload: dict[str, Any]) -> SpotLight:
        return SpotLight(
            color=cls._as_vec3(payload.get("color"), (1.0, 1.0, 1.0)),
            intensity=float(payload.get("intensity", 12.0)),
            position=cls._as_vec3(payload.get("position"), (0.0, 4.0, 0.0)),
            direction=cls._as_vec3(payload.get("direction"), (0.0, -1.0, 0.0)),
            angle_degrees=float(payload.get("angle_degrees", 35.0)),
        )

    @classmethod
    def _sun_light_from_dict(cls, payload: dict[str, Any]) -> SunLight:
        return SunLight(
            color=cls._as_vec3(payload.get("color"), (1.0, 0.98, 0.92)),
            intensity=float(payload.get("intensity", 2.0)),
            direction=cls._as_vec3(payload.get("direction"), (-0.5, -1.0, -0.25)),
        )

    @classmethod
    def _area_light_from_dict(cls, payload: dict[str, Any]) -> AreaLight:
        return AreaLight(
            color=cls._as_vec3(payload.get("color"), (1.0, 1.0, 1.0)),
            intensity=float(payload.get("intensity", 15.0)),
            position=cls._as_vec3(payload.get("position"), (0.0, 3.0, 0.0)),
            size=cls._as_vec3(payload.get("size"), (1.0, 1.0, 0.1)),
        )

    @classmethod
    def from_dict(cls, payload: dict[str, Any]) -> "Scene":
        scene = cls(name=str(payload.get("name", "Untitled")))

        cam = payload.get("camera", {})
        scene.camera = Camera(
            transform=cls._transform_from_dict(cam.get("transform")),
            fov_degrees=float(cam.get("fov_degrees", 60.0)),
        )
        scene.timeline = cls._timeline_from_dict(payload.get("timeline"))
        scene.objects = [cls._mesh_object_from_dict(obj) for obj in payload.get("objects", [])]
        scene.animations = [
            cls._object_animation_from_dict(animation)
            for animation in payload.get("animations", [])
        ]
        scene.point_lights = [
            cls._point_light_from_dict(light) for light in payload.get("point_lights", [])
        ]
        scene.spot_lights = [
            cls._spot_light_from_dict(light) for light in payload.get("spot_lights", [])
        ]
        scene.sun_lights = [
            cls._sun_light_from_dict(light) for light in payload.get("sun_lights", [])
        ]
        scene.area_lights = [
            cls._area_light_from_dict(light) for light in payload.get("area_lights", [])
        ]
        return scene


class PathTracer:
    """Simple path tracing facade with optional GPU backend."""

    def __init__(self, scene: Scene, samples_per_pixel: int = 16, max_bounces: int = 4):
        self.scene = scene
        self.samples_per_pixel = samples_per_pixel
        self.max_bounces = max_bounces

    def render(self, width: int, height: int, use_gpu: bool = False) -> list[list[Vec3]]:
        if use_gpu:
            try:
                return self._render_gpu(width, height)
            except Exception:
                return self._render_cpu(width, height)
        return self._render_cpu(width, height)

    def render_to_ppm(self, path: str | Path, width: int, height: int, use_gpu: bool = False) -> None:
        frame = self.render(width=width, height=height, use_gpu=use_gpu)
        dst = Path(path)
        with dst.open("w", encoding="utf-8") as f:
            f.write(f"P3\n{width} {height}\n255\n")
            for row in frame:
                pixels = []
                for r, g, b in row:
                    pixels.extend(
                        (
                            str(int(max(0.0, min(1.0, r)) * 255)),
                            str(int(max(0.0, min(1.0, g)) * 255)),
                            str(int(max(0.0, min(1.0, b)) * 255)),
                        )
                    )
                f.write(" ".join(pixels) + "\n")

    def _shade(self, x: int, y: int, width: int, height: int) -> Vec3:
        u = x / max(1, width - 1)
        v = y / max(1, height - 1)
        sun_strength = sum(light.intensity for light in self.scene.sun_lights)
        spot_strength = sum(light.intensity for light in self.scene.spot_lights)
        point_strength = sum(light.intensity for light in self.scene.point_lights)
        area_strength = sum(light.intensity for light in self.scene.area_lights)
        total_light = sun_strength + spot_strength + point_strength + area_strength
        gain = min(1.0, 0.04 + math.log1p(total_light) * 0.1)
        return _mul((u, v, 0.2), gain)

    def _render_cpu(self, width: int, height: int) -> list[list[Vec3]]:
        return [[self._shade(x, y, width, height) for x in range(width)] for y in range(height)]

    def _render_gpu(self, width: int, height: int) -> list[list[Vec3]]:
        import cupy as cp

        x = cp.linspace(0, 1, width)
        y = cp.linspace(0, 1, height)
        xx, yy = cp.meshgrid(x, y)
        total_light = (
            sum(light.intensity for light in self.scene.sun_lights)
            + sum(light.intensity for light in self.scene.spot_lights)
            + sum(light.intensity for light in self.scene.point_lights)
            + sum(light.intensity for light in self.scene.area_lights)
        )
        gain = min(1.0, 0.04 + math.log1p(total_light) * 0.1)
        blue = cp.full_like(xx, 0.2)
        rgb = cp.stack([xx * gain, yy * gain, blue * gain], axis=-1)
        return cp.asnumpy(rgb).tolist()

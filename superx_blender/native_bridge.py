from __future__ import annotations

import ctypes
import os
from pathlib import Path
from typing import List

from .python_renderer import RenderSettings, SceneData


SX_DEVICE_CPU = 0
SX_DEVICE_CUDA = 1


class NativeUnavailable(RuntimeError):
    pass


class SxRenderSettings(ctypes.Structure):
    _fields_ = [
        ("width", ctypes.c_int),
        ("height", ctypes.c_int),
        ("samples", ctypes.c_int),
        ("max_bounces", ctypes.c_int),
        ("seed", ctypes.c_uint32),
    ]


class NativeBridge:
    def __init__(self, dll_path: Path):
        self.dll_path = dll_path
        self.dll = ctypes.CDLL(str(dll_path))
        self._configure_signatures()
        self.ctx = self.dll.sxCreateContext()
        if not self.ctx:
            raise NativeUnavailable("SuperX native context could not be created")

    def _configure_signatures(self):
        self.dll.sxCreateContext.restype = ctypes.c_void_p
        self.dll.sxDestroyContext.argtypes = [ctypes.c_void_p]
        self.dll.sxSetDevice.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_int]
        self.dll.sxSetDevice.restype = ctypes.c_int
        self.dll.sxUploadScene.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_size_t]
        self.dll.sxUploadScene.restype = ctypes.c_int
        self.dll.sxRenderFrame.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.POINTER(SxRenderSettings)]
        self.dll.sxRenderFrame.restype = ctypes.c_int
        self.dll.sxGetFramebuffer.argtypes = [ctypes.c_void_p, ctypes.POINTER(ctypes.c_float), ctypes.c_size_t]
        self.dll.sxGetFramebuffer.restype = ctypes.c_int
        self.dll.sxCancel.argtypes = [ctypes.c_void_p]
        self.dll.sxGetStats.argtypes = [ctypes.c_void_p]
        self.dll.sxGetStats.restype = ctypes.c_char_p

    def close(self):
        if getattr(self, "ctx", None):
            self.dll.sxDestroyContext(self.ctx)
            self.ctx = None

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        self.close()

    def render(self, scene: SceneData, settings: RenderSettings, device: str, frame_index: int) -> List[List[float]]:
        device_id = SX_DEVICE_CUDA if device == "CUDA" else SX_DEVICE_CPU
        if self.dll.sxSetDevice(self.ctx, device_id, 0) != 0:
            raise NativeUnavailable("SuperX native device selection failed")

        blob = scene_to_native_blob(scene).encode("utf-8")
        if self.dll.sxUploadScene(self.ctx, blob, len(blob)) != 0:
            raise NativeUnavailable("SuperX native scene upload failed")

        native_settings = SxRenderSettings(
            int(settings.width),
            int(settings.height),
            int(settings.samples),
            int(settings.max_bounces),
            int(settings.seed),
        )
        if self.dll.sxRenderFrame(self.ctx, int(frame_index), ctypes.byref(native_settings)) != 0:
            raise NativeUnavailable("SuperX native render failed")

        float_count = settings.width * settings.height * 4
        buffer = (ctypes.c_float * float_count)()
        if self.dll.sxGetFramebuffer(self.ctx, buffer, float_count) != 0:
            raise NativeUnavailable("SuperX native framebuffer copy failed")

        pixels = []
        for i in range(0, float_count, 4):
            pixels.append([float(buffer[i]), float(buffer[i + 1]), float(buffer[i + 2]), float(buffer[i + 3])])
        return pixels


def find_native_dll() -> Path:
    env_path = os.environ.get("SUPERX_NATIVE_DLL")
    candidates = []
    if env_path:
        candidates.append(Path(env_path))
    here = Path(__file__).resolve().parent
    candidates.extend([
        here / "superx_native.dll",
        here.parent / "build" / "Release" / "superx_native.dll",
        here.parent / "build" / "superx_native.dll",
    ])
    for path in candidates:
        if path.exists():
            return path
    raise NativeUnavailable("superx_native.dll was not found")


def try_create_bridge() -> NativeBridge:
    return NativeBridge(find_native_dll())


def scene_to_native_blob(scene: SceneData) -> str:
    lines = ["SXSCENE 0.2"]
    if scene.camera:
        c = scene.camera
        lines.append(
            "camera "
            f"{c.origin.x} {c.origin.y} {c.origin.z} "
            f"{c.forward.x} {c.forward.y} {c.forward.z} "
            f"{c.right.x} {c.right.y} {c.right.z} "
            f"{c.up.x} {c.up.y} {c.up.z} {c.fov_y}"
        )
    lines.append(f"world {scene.world_color.x} {scene.world_color.y} {scene.world_color.z}")
    for mat in scene.materials:
        lines.append(
            "mat "
            f"{mat.base_color.x} {mat.base_color.y} {mat.base_color.z} "
            f"{mat.metallic} {mat.roughness} {mat.alpha} "
            f"{mat.emission_color.x} {mat.emission_color.y} {mat.emission_color.z} {mat.emission_strength}"
        )
    for light in scene.lights:
        lines.append(
            "light "
            f"{light.type} {light.color.x} {light.color.y} {light.color.z} {light.energy} "
            f"{light.position.x} {light.position.y} {light.position.z} "
            f"{light.direction.x} {light.direction.y} {light.direction.z} "
            f"{light.size} {light.size_y} {light.spot_angle} {light.spot_blend}"
        )
    for tri in scene.triangles:
        values = [
            tri.v0.x, tri.v0.y, tri.v0.z, tri.v1.x, tri.v1.y, tri.v1.z, tri.v2.x, tri.v2.y, tri.v2.z,
            tri.n0.x, tri.n0.y, tri.n0.z, tri.n1.x, tri.n1.y, tri.n1.z, tri.n2.x, tri.n2.y, tri.n2.z,
            tri.uv0[0], tri.uv0[1], tri.uv1[0], tri.uv1[1], tri.uv2[0], tri.uv2[1], tri.material_index,
        ]
        lines.append("tri " + " ".join(str(v) for v in values))
    return "\n".join(lines) + "\n"

from __future__ import annotations

import ctypes
import os
from pathlib import Path
from typing import Iterator, List, Optional, Tuple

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
        ("pixel_filter_width", ctypes.c_float),
        ("denoise", ctypes.c_int),
        ("denoise_strength", ctypes.c_float),
        ("denoise_passes", ctypes.c_int),
        ("transparent_bounces", ctypes.c_int),
        ("motion_blur", ctypes.c_int),
        ("shutter_open", ctypes.c_float),
        ("shutter_close", ctypes.c_float),
        ("shutter_samples", ctypes.c_int),
    ]


class SxProgress(ctypes.Structure):
    _fields_ = [
        ("current_sample", ctypes.c_int),
        ("target_samples", ctypes.c_int),
        ("done", ctypes.c_int),
    ]


class NativeBridge:
    def __init__(self, dll_path: Path):
        self.dll_path = dll_path
        self.dll = ctypes.CDLL(str(dll_path))
        self._configure_signatures()
        self.ctx = self.dll.sxCreateContext()
        if not self.ctx:
            raise NativeUnavailable("SuperX native context could not be created")

    def _optional(self, name: str):
        return getattr(self.dll, name, None)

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

        begin = self._optional("sxBeginFrame")
        if begin:
            begin.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.POINTER(SxRenderSettings)]
            begin.restype = ctypes.c_int
        render_samples = self._optional("sxRenderSamples")
        if render_samples:
            render_samples.argtypes = [ctypes.c_void_p, ctypes.c_int]
            render_samples.restype = ctypes.c_int
        progress = self._optional("sxGetProgress")
        if progress:
            progress.argtypes = [ctypes.c_void_p, ctypes.POINTER(SxProgress)]
            progress.restype = ctypes.c_int
        end = self._optional("sxEndFrame")
        if end:
            end.argtypes = [ctypes.c_void_p]
            end.restype = ctypes.c_int
        info = self._optional("sxGetDeviceInfo")
        if info:
            info.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_size_t]
            info.restype = ctypes.c_int
        aux = self._optional("sxGetAuxBuffer")
        if aux:
            aux.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.POINTER(ctypes.c_float), ctypes.c_size_t]
            aux.restype = ctypes.c_int

    def close(self):
        if getattr(self, "ctx", None):
            self.dll.sxDestroyContext(self.ctx)
            self.ctx = None

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        self.close()

    def _settings(self, settings: RenderSettings) -> SxRenderSettings:
        return SxRenderSettings(
            int(settings.width),
            int(settings.height),
            int(settings.samples),
            int(settings.max_bounces),
            int(settings.seed),
            float(settings.pixel_filter_width),
            int(bool(settings.denoise)),
            float(settings.denoise_strength),
            int(settings.denoise_passes),
            int(settings.transparent_bounces),
            int(bool(settings.motion_blur)),
            float(settings.shutter_open),
            float(settings.shutter_close),
            int(settings.shutter_samples),
        )

    def _select_and_upload(self, scene: SceneData, device: str):
        device_id = SX_DEVICE_CUDA if device == "CUDA" else SX_DEVICE_CPU
        if self.dll.sxSetDevice(self.ctx, device_id, 0) != 0:
            raise NativeUnavailable("SuperX native device selection failed")

        blob = scene_to_native_blob(scene).encode("utf-8")
        if self.dll.sxUploadScene(self.ctx, blob, len(blob)) != 0:
            raise NativeUnavailable("SuperX native scene upload failed")

    def render(self, scene: SceneData, settings: RenderSettings, device: str, frame_index: int) -> List[List[float]]:
        self._select_and_upload(scene, device)
        native_settings = self._settings(settings)
        if self.dll.sxRenderFrame(self.ctx, int(frame_index), ctypes.byref(native_settings)) != 0:
            raise NativeUnavailable("SuperX native render failed")
        return self._framebuffer(settings.width, settings.height)

    def render_progressive(
        self,
        scene: SceneData,
        settings: RenderSettings,
        device: str,
        frame_index: int,
        batch_size: int,
    ) -> Iterator[Tuple[int, int, List[List[float]]]]:
        begin = self._optional("sxBeginFrame")
        render_samples = self._optional("sxRenderSamples")
        get_progress = self._optional("sxGetProgress")
        end = self._optional("sxEndFrame")
        if not begin or not render_samples or not get_progress or not end:
            yield settings.samples, settings.samples, self.render(scene, settings, device, frame_index)
            return

        self._select_and_upload(scene, device)
        native_settings = self._settings(settings)
        if begin(self.ctx, int(frame_index), ctypes.byref(native_settings)) != 0:
            raise NativeUnavailable("SuperX native begin frame failed")
        try:
            while True:
                if render_samples(self.ctx, int(batch_size)) != 0:
                    raise NativeUnavailable("SuperX native progressive render failed")
                progress = SxProgress()
                if get_progress(self.ctx, ctypes.byref(progress)) != 0:
                    raise NativeUnavailable("SuperX native progress failed")
                yield int(progress.current_sample), int(progress.target_samples), self._framebuffer(settings.width, settings.height)
                if progress.done:
                    break
        finally:
            end(self.ctx)

    def _framebuffer(self, width: int, height: int) -> List[List[float]]:
        float_count = int(width) * int(height) * 4
        buffer = (ctypes.c_float * float_count)()
        if self.dll.sxGetFramebuffer(self.ctx, buffer, float_count) != 0:
            raise NativeUnavailable("SuperX native framebuffer copy failed")
        pixels = []
        for i in range(0, float_count, 4):
            pixels.append([float(buffer[i]), float(buffer[i + 1]), float(buffer[i + 2]), float(buffer[i + 3])])
        return pixels

    def device_info(self) -> str:
        info = self._optional("sxGetDeviceInfo")
        if not info:
            return "SuperX native device info unavailable"
        buffer = ctypes.create_string_buffer(2048)
        if info(self.ctx, buffer, len(buffer)) != 0:
            return "SuperX native device info failed"
        return buffer.value.decode("utf-8", "replace")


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


def _v(v):
    return f"{v.x} {v.y} {v.z}"


def scene_to_native_blob(scene: SceneData) -> str:
    lines = ["SXSCENE 0.3"]
    if scene.camera:
        c = scene.camera
        lines.append(
            "camera "
            f"{_v(c.origin)} {_v(c.forward)} {_v(c.right)} {_v(c.up)} {c.fov_y} "
            f"{c.shift_x} {c.shift_y} {c.clip_start} {c.clip_end} {c.aperture_radius} {c.focus_distance}"
        )
    lines.append(f"world {_v(scene.world_color)}")
    for mat in scene.materials:
        lines.append(
            "mat "
            f"{_v(mat.base_color)} {mat.metallic} {mat.roughness} {mat.alpha} {mat.alpha_threshold} "
            f"{_v(mat.emission_color)} {mat.emission_strength} {mat.glow_radius} "
            f"{mat.transmission} {mat.ior} {mat.glass_roughness} {_v(mat.absorption_color)} {mat.absorption_distance} "
            f"{int(mat.transparent_shadows)} {mat.sss_weight} {mat.sss_scale} {_v(mat.sss_radius)} {_v(mat.sss_color)} "
            f"{mat.normal_strength} {mat.base_color_texture if mat.base_color_texture is not None else -1} {mat.normal_texture if mat.normal_texture is not None else -1}"
        )
    for light in scene.lights:
        lines.append(
            "light "
            f"{light.type} {_v(light.color)} {light.energy} {_v(light.position)} {_v(light.direction)} "
            f"{light.size} {light.size_y} {light.spot_angle} {light.spot_blend} {light.samples} {light.softness} "
            f"{int(light.visible)} {int(light.diffuse)} {int(light.glossy)}"
        )
    for tri in scene.triangles:
        values = [
            tri.v0.x, tri.v0.y, tri.v0.z, tri.v1.x, tri.v1.y, tri.v1.z, tri.v2.x, tri.v2.y, tri.v2.z,
            tri.n0.x, tri.n0.y, tri.n0.z, tri.n1.x, tri.n1.y, tri.n1.z, tri.n2.x, tri.n2.y, tri.n2.z,
            tri.uv0[0], tri.uv0[1], tri.uv1[0], tri.uv1[1], tri.uv2[0], tri.uv2[1],
            tri.material_index, tri.motion.x, tri.motion.y, tri.motion.z,
        ]
        lines.append("tri " + " ".join(str(v) for v in values))
    return "\n".join(lines) + "\n"

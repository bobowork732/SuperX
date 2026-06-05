import bpy

from . import native_bridge, python_renderer, scene_export


class SuperXRenderEngine(bpy.types.RenderEngine):
    bl_idname = "SUPERX"
    bl_label = "SuperX"
    bl_use_preview = True
    bl_use_postprocess = True
    bl_use_gpu_context = False

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._native_status = ""

    def __del__(self):
        super().__del__()

    def _write_result(self, pixels, width, height):
        rect = python_renderer.to_blender_rect(pixels, width, height)
        result = self.begin_result(0, 0, width, height)
        try:
            result.layers[0].passes["Combined"].rect = rect
        except Exception:
            result.layers[0].rect = rect
        self.end_result(result)

    def render(self, depsgraph):
        scene = depsgraph.scene
        render = scene.render
        scale = render.resolution_percentage / 100.0
        width = max(1, int(render.resolution_x * scale))
        height = max(1, int(render.resolution_y * scale))

        if self.is_preview:
            self._write_result(python_renderer.render_preview(width, height), width, height)
            return

        settings = scene.superx
        render_settings = python_renderer.RenderSettings(
            width=width,
            height=height,
            samples=settings.samples,
            max_bounces=settings.max_bounces,
            seed=settings.seed,
        )

        self.update_stats("SuperX", "Exporting Blender scene")
        superx_scene = scene_export.export_scene(depsgraph)

        pixels = None
        status_parts = []
        if settings.device == "CUDA":
            try:
                self.update_stats("SuperX", "Rendering with native CUDA")
                with native_bridge.try_create_bridge() as bridge:
                    pixels = bridge.render(superx_scene, render_settings, "CUDA", scene.frame_current)
                status_parts.append("Native CUDA")
            except Exception as exc:
                status_parts.append(f"CUDA unavailable, Python CPU fallback: {exc}")

        if pixels is None:
            try:
                self.update_stats("SuperX", "Rendering with native CPU")
                with native_bridge.try_create_bridge() as bridge:
                    pixels = bridge.render(superx_scene, render_settings, "CPU", scene.frame_current)
                status_parts.append("Native CPU")
            except Exception as exc:
                if settings.device == "CPU":
                    status_parts.append(f"Native unavailable, Python CPU fallback: {exc}")
                self.update_stats("SuperX", "Rendering with Python CPU fallback")
                pixels = python_renderer.render_scene(
                    superx_scene,
                    render_settings,
                    progress=self.update_progress,
                    cancelled=self.test_break,
                )
                status_parts.append("Python CPU")

        settings.last_status = " / ".join(status_parts[-2:]) if status_parts else "Rendered"
        self._write_result(pixels, width, height)


classes = (SuperXRenderEngine,)


def register():
    for cls in classes:
        bpy.utils.register_class(cls)


def unregister():
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)

import bpy

from . import native_bridge, python_renderer, scene_export
from .denoiser import apply_glow, denoise_pixels


class SuperXRenderEngine(bpy.types.RenderEngine):
    bl_idname = "SUPERX"
    bl_label = "SuperX"
    bl_use_preview = True
    bl_use_postprocess = True
    bl_use_gpu_context = True

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._viewport_scene = None
        self._viewport_pixels = None
        self._viewport_sample = 0

    def __del__(self):
        super().__del__()

    def _dimensions(self, scene):
        render = scene.render
        scale = render.resolution_percentage / 100.0
        return max(1, int(render.resolution_x * scale)), max(1, int(render.resolution_y * scale))

    def _settings(self, scene, width, height, samples):
        sx = scene.superx
        return python_renderer.RenderSettings(
            width=width,
            height=height,
            samples=samples,
            max_bounces=sx.max_bounces,
            seed=sx.seed,
            pixel_filter_width=sx.pixel_filter_width,
            denoise=sx.denoise,
            denoise_strength=sx.denoise_strength,
            denoise_passes=sx.denoise_passes,
            glow=sx.glow,
            glow_strength=sx.glow_strength,
            glow_radius=sx.glow_radius,
            transparent_bounces=sx.transparent_bounces,
            motion_blur=sx.motion_blur,
            shutter_open=sx.shutter_open,
            shutter_close=sx.shutter_close,
            shutter_samples=sx.shutter_samples,
        )

    def _write_result(self, pixels, width, height, final=True):
        rect = python_renderer.to_blender_rect(pixels, width, height)
        result = self.begin_result(0, 0, width, height)
        try:
            result.layers[0].passes["Combined"].rect = rect
        except Exception:
            result.layers[0].rect = rect
        if final:
            self.end_result(result)
        else:
            self.update_result(result)

    def _postprocess(self, pixels, settings):
        out = pixels
        if settings.denoise:
            out = denoise_pixels(out, settings.width, settings.height, settings.denoise_strength, settings.denoise_passes)
        if settings.glow:
            out = apply_glow(out, settings.width, settings.height, settings.glow_strength, settings.glow_radius)
        return out

    def _device_order(self, requested):
        if requested == "CUDA":
            return ("CUDA", "CPU")
        if requested == "CPU":
            return ("CPU",)
        return ("CUDA", "CPU")

    def _render_native_progressive(self, scene_data, settings, scene, device):
        with native_bridge.try_create_bridge() as bridge:
            for current, target, pixels in bridge.render_progressive(scene_data, settings, device, scene.frame_current, scene.superx.progressive_batch):
                scene.superx.current_sample = current
                scene.superx.target_samples = target
                scene.superx.last_status = f"Native {device}: Sample {current}/{target}"
                self.update_stats("SuperX", scene.superx.last_status)
                self.update_progress(current / max(target, 1))
                self._write_result(pixels, settings.width, settings.height, final=current >= target)
                if self.test_break():
                    break
            return pixels

    def _render_python_progressive(self, scene_data, settings, scene):
        sx = scene.superx
        raw_settings = python_renderer.RenderSettings(**{**settings.__dict__, "denoise": False, "glow": False})
        accum = None
        done = 0
        target = settings.samples
        while done < target:
            if self.test_break():
                break
            batch = min(sx.progressive_batch, target - done)
            batch_pixels = python_renderer.render_scene(
                scene_data,
                raw_settings,
                progress=lambda p: self.update_progress((done + p * batch) / max(target, 1)),
                cancelled=self.test_break,
                sample_offset=done,
                sample_count=batch,
            )
            accum = python_renderer.accumulate_pixels(accum, batch_pixels, done, batch)
            done += batch
            sx.current_sample = done
            sx.target_samples = target
            sx.last_status = f"Python CPU: Sample {done}/{target}"
            self.update_stats("SuperX", sx.last_status)
            preview = self._postprocess(accum, settings) if done >= target else accum
            self._write_result(preview, settings.width, settings.height, final=done >= target)
        return accum or python_renderer.render_preview(settings.width, settings.height)

    def render(self, depsgraph):
        scene = depsgraph.scene
        width, height = self._dimensions(scene)
        sx = scene.superx

        if self.is_preview:
            preview_settings = self._settings(scene, width, height, sx.preview_samples)
            preview_settings.denoise = sx.denoise_preview
            pixels = python_renderer.render_preview(width, height)
            if sx.denoise_preview:
                pixels = denoise_pixels(pixels, width, height, sx.denoise_strength, max(1, min(sx.denoise_passes, 2)))
            self._write_result(pixels, width, height)
            return

        settings = self._settings(scene, width, height, sx.samples)
        sx.current_sample = 0
        sx.target_samples = settings.samples
        self.update_stats("SuperX", "Exporting Blender scene")
        superx_scene = scene_export.export_scene(depsgraph)

        last_error = None
        for device in self._device_order(sx.device):
            try:
                self.update_stats("SuperX", f"Rendering with native {device}")
                self._render_native_progressive(superx_scene, settings, scene, device)
                return
            except Exception as exc:
                last_error = exc
                if sx.device == "CUDA":
                    sx.last_status = f"CUDA unavailable, falling back: {exc}"

        sx.last_status = f"Native unavailable, Python CPU fallback: {last_error}"
        self.update_stats("SuperX", sx.last_status)
        final_pixels = self._render_python_progressive(superx_scene, settings, scene)
        self._write_result(self._postprocess(final_pixels, settings), width, height, final=True)

    def view_update(self, context, depsgraph):
        scene = depsgraph.scene
        self._viewport_scene = scene_export.export_scene(depsgraph)
        self._viewport_sample = 0
        scene.superx.last_status = "Viewport scene updated"

    def view_draw(self, context, depsgraph):
        scene = depsgraph.scene
        sx = scene.superx
        if self._viewport_scene is None:
            self.view_update(context, depsgraph)
        width = max(16, int(context.region.width * sx.viewport_scale))
        height = max(16, int(context.region.height * sx.viewport_scale))
        settings = self._settings(scene, width, height, sx.viewport_samples)
        settings.denoise = sx.viewport_denoise
        batch = min(sx.progressive_batch, max(1, sx.viewport_samples - self._viewport_sample))
        pixels = python_renderer.render_scene(
            self._viewport_scene,
            python_renderer.RenderSettings(**{**settings.__dict__, "denoise": False, "glow": False}),
            sample_offset=self._viewport_sample,
            sample_count=batch,
        )
        if self._viewport_pixels is None or self._viewport_sample == 0:
            self._viewport_pixels = pixels
        else:
            self._viewport_pixels = python_renderer.accumulate_pixels(self._viewport_pixels, pixels, self._viewport_sample, batch)
        self._viewport_sample = min(self._viewport_sample + batch, sx.viewport_samples)
        sx.current_sample = self._viewport_sample
        sx.target_samples = sx.viewport_samples
        sx.last_status = f"Viewport Sample {sx.current_sample}/{sx.target_samples}"
        self.update_stats("SuperX", sx.last_status)
        # Blender viewport drawing requires an active GPU context. The render session is
        # maintained here; final GPU texture presentation is verified inside Blender.


classes = (SuperXRenderEngine,)


def register():
    for cls in classes:
        bpy.utils.register_class(cls)


def unregister():
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)

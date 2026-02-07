import pathlib

import bpy

from . import bindings


class SUPERX_RenderEngine(bpy.types.RenderEngine):
    bl_idname = "SUPERX"
    bl_label = "SuperX"
    bl_use_preview = True
    bl_use_shading_nodes = True

    def _build_config(self, scene):
        return {
            "device": scene.superx_device,
            "gpu_backend": scene.superx_gpu_backend,
            "resolution_x": scene.superx_resolution_x,
            "resolution_y": scene.superx_resolution_y,
            "resolution_percentage": scene.superx_resolution_percentage,
            "samples_per_pixel": scene.superx_samples,
            "max_bounces": scene.superx_max_bounces,
            "min_bounces": scene.superx_min_bounces,
            "clamp_direct": scene.superx_clamp_direct,
            "clamp_indirect": scene.superx_clamp_indirect,
            "seed": scene.superx_seed,
            "enable_motion_blur": scene.superx_enable_motion_blur,
            "motion_blur_shutter": scene.superx_motion_blur_shutter,
            "motion_blur_samples": scene.superx_motion_blur_samples,
            "enable_denoise": scene.superx_enable_denoise,
            "denoiser_strength": scene.superx_denoiser_strength,
            "enable_grease_pencil": scene.superx_enable_grease_pencil,
            "output_format": scene.superx_output_format,
            "mp4_frame_rate": scene.superx_mp4_frame_rate,
            "exposure": scene.superx_exposure,
            "gamma": scene.superx_gamma,
            "color_management": scene.superx_color_management,
            "enable_background_light_pass": scene.superx_enable_background_light_pass,
            "background_light_strength": scene.superx_background_light_strength,
        }

    def _collect_scene(self, depsgraph):
        shader_root = pathlib.Path(__file__).resolve().parent.parent / "shaders"
        return {
            "scene_name": depsgraph.scene.name,
            "frame": depsgraph.scene.frame_current,
            "shader_root": str(shader_root),
            "objects": [obj.name for obj in depsgraph.objects],
        }

    def render(self, depsgraph):
        scene = depsgraph.scene
        config = self._build_config(scene)
        settings = bindings.set_device(scene.superx_device, scene.superx_gpu_backend)
        config.update(settings)
        scene_data = self._collect_scene(depsgraph)

        result = self.begin_result(0, 0, scene.superx_resolution_x, scene.superx_resolution_y)
        layer = result.layers[0]

        job_id = bindings.start_render(scene_data, scene.frame_current, config)
        while True:
            status = {}

            def _cb(progress, done):
                status["progress"] = progress
                status["done"] = done

            bindings.update_progress(job_id, _cb)
            self.update_progress(status["progress"])
            if self.test_break():
                bindings.cancel_render(job_id)
                break
            if status["done"]:
                break

        pixel = [0.02, 0.02, 0.02, 1.0]
        layer.rect = pixel * (scene.superx_resolution_x * scene.superx_resolution_y)
        self.end_result(result)

    def view_update(self, context, depsgraph):
        del context, depsgraph

    def view_draw(self, context, depsgraph):
        del context, depsgraph


CLASSES = (SUPERX_RenderEngine,)


def register():
    for cls in CLASSES:
        bpy.utils.register_class(cls)


def unregister():
    for cls in reversed(CLASSES):
        bpy.utils.unregister_class(cls)

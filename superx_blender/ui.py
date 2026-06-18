import bpy


class _SuperXPanel:
    bl_space_type = "PROPERTIES"
    bl_region_type = "WINDOW"
    COMPAT_ENGINES = {"SUPERX"}

    @classmethod
    def poll(cls, context):
        scene = getattr(context, "scene", None)
        return bool(scene and scene.render.engine == "SUPERX")


class SUPERX_PT_render_device(_SuperXPanel, bpy.types.Panel):
    bl_label = "SuperX Device"
    bl_context = "render"

    def draw(self, context):
        layout = self.layout
        settings = context.scene.superx
        layout.label(text="Owner: trd bobo")
        layout.prop(settings, "device")
        layout.prop(settings, "tile_size")
        layout.prop(settings, "cpu_threads")
        layout.label(text=f"Status: {settings.last_status}")


class SUPERX_PT_sampling(_SuperXPanel, bpy.types.Panel):
    bl_label = "SuperX Sampling"
    bl_context = "render"

    def draw(self, context):
        layout = self.layout
        settings = context.scene.superx
        row = layout.row(align=True)
        row.prop(settings, "samples")
        row.prop(settings, "preview_samples")
        layout.prop(settings, "viewport_samples")
        layout.prop(settings, "progressive_batch")
        layout.prop(settings, "max_bounces")
        layout.prop(settings, "transparent_bounces")
        layout.prop(settings, "pixel_filter_width")
        layout.prop(settings, "adaptive_sampling")
        if settings.adaptive_sampling:
            layout.prop(settings, "adaptive_threshold")
        layout.prop(settings, "seed")
        layout.label(text=f"Sample {settings.current_sample}/{settings.target_samples}")


class SUPERX_PT_denoise(_SuperXPanel, bpy.types.Panel):
    bl_label = "SuperX Denoise"
    bl_context = "render"

    def draw(self, context):
        layout = self.layout
        settings = context.scene.superx
        layout.prop(settings, "denoise")
        if settings.denoise:
            layout.prop(settings, "denoise_strength")
            layout.prop(settings, "denoise_passes")
            layout.prop(settings, "denoise_preview")
        layout.prop(settings, "glow")
        if settings.glow:
            layout.prop(settings, "glow_strength")
            layout.prop(settings, "glow_radius")


class SUPERX_PT_viewport(_SuperXPanel, bpy.types.Panel):
    bl_label = "SuperX Viewport"
    bl_context = "render"

    def draw(self, context):
        layout = self.layout
        settings = context.scene.superx
        layout.prop(settings, "viewport_samples")
        layout.prop(settings, "viewport_scale")
        layout.prop(settings, "viewport_denoise")
        layout.label(text="Rendered viewport uses progressive sample batches.")


class SUPERX_PT_camera(_SuperXPanel, bpy.types.Panel):
    bl_label = "SuperX Camera"
    bl_context = "render"

    def draw(self, context):
        layout = self.layout
        scene = context.scene
        settings = scene.superx
        layout.prop(settings, "use_blender_resolution")
        layout.prop(settings, "lock_camera_ratio")
        layout.prop(settings, "use_render_border")

        camera = scene.camera.data if scene.camera else None
        if camera:
            layout.separator()
            layout.label(text="Blender Camera")
            layout.prop(camera, "lens")
            layout.prop(camera, "sensor_fit")
            layout.prop(camera, "sensor_width")
            layout.prop(camera, "sensor_height")
            layout.prop(camera, "shift_x")
            layout.prop(camera, "shift_y")
            layout.prop(camera, "clip_start")
            layout.prop(camera, "clip_end")
            layout.prop(camera.dof, "use_dof")
            if camera.dof.use_dof:
                layout.prop(camera.dof, "focus_distance")
                layout.prop(camera.dof, "aperture_fstop")


class SUPERX_PT_motion_blur(_SuperXPanel, bpy.types.Panel):
    bl_label = "SuperX Motion Blur"
    bl_context = "render"

    def draw(self, context):
        layout = self.layout
        settings = context.scene.superx
        layout.prop(settings, "motion_blur")
        if settings.motion_blur:
            layout.prop(settings, "shutter_open")
            layout.prop(settings, "shutter_close")
            layout.prop(settings, "shutter_samples")


class SUPERX_PT_light_settings(_SuperXPanel, bpy.types.Panel):
    bl_label = "SuperX Light Settings"
    bl_context = "data"

    @classmethod
    def poll(cls, context):
        obj = getattr(context, "object", None)
        return bool(obj and obj.type == "LIGHT" and context.scene and context.scene.render.engine == "SUPERX")

    def draw(self, context):
        layout = self.layout
        light = context.object.data
        layout.prop(light, "energy")
        layout.prop(light, "color")
        if hasattr(light, "size"):
            layout.prop(light, "size")
        if hasattr(light, "size_y"):
            layout.prop(light, "size_y")
        if light.type == "SPOT":
            layout.prop(light, "spot_size")
            layout.prop(light, "spot_blend")
        layout.separator()
        layout.prop(light, "superx_samples")
        layout.prop(light, "superx_softness")
        layout.prop(light, "superx_visible")
        layout.prop(light, "superx_diffuse")
        layout.prop(light, "superx_glossy")


class SUPERX_PT_material_settings(_SuperXPanel, bpy.types.Panel):
    bl_label = "SuperX Material Settings"
    bl_context = "material"

    @classmethod
    def poll(cls, context):
        return bool(context.material and context.scene and context.scene.render.engine == "SUPERX")

    def draw(self, context):
        layout = self.layout
        mat = context.material
        layout.operator("superx.convert_cycles_materials", icon="MATERIAL")
        layout.prop(mat, "superx_use_settings")
        layout.prop(mat, "superx_roughness")
        layout.prop(mat, "superx_normal_strength")
        layout.separator()
        layout.label(text="Glass / Transparent")
        layout.prop(mat, "superx_transmission")
        layout.prop(mat, "superx_ior")
        layout.prop(mat, "superx_glass_roughness")
        layout.prop(mat, "superx_absorption_color")
        layout.prop(mat, "superx_absorption_distance")
        layout.prop(mat, "superx_alpha_threshold")
        layout.prop(mat, "superx_shadow_transparency")
        layout.separator()
        layout.label(text="Glow")
        layout.prop(mat, "superx_emission_strength")
        layout.prop(mat, "superx_glow_radius")
        layout.separator()
        layout.label(text="Subsurface Scattering")
        layout.prop(mat, "superx_sss_weight")
        layout.prop(mat, "superx_sss_scale")
        layout.prop(mat, "superx_sss_radius")
        layout.prop(mat, "superx_sss_color")


def _compatible_panels():
    exclude = {
        "RENDER_PT_eevee_next_sampling",
        "RENDER_PT_eevee_next_raytracing",
        "RENDER_PT_eevee_next_shadows",
        "RENDER_PT_eevee_next_indirect_lighting",
        "RENDER_PT_eevee_next_film",
        "RENDER_PT_cycles_sampling",
        "RENDER_PT_cycles_light_paths",
        "RENDER_PT_cycles_film",
        "RENDER_PT_cycles_performance",
        "RENDER_PT_cycles_device",
    }
    panels = []
    for panel in bpy.types.Panel.__subclasses__():
        engines = getattr(panel, "COMPAT_ENGINES", None)
        if engines and "BLENDER_RENDER" in engines and panel.__name__ not in exclude:
            panels.append(panel)
    return panels


classes = (
    SUPERX_PT_render_device,
    SUPERX_PT_sampling,
    SUPERX_PT_denoise,
    SUPERX_PT_viewport,
    SUPERX_PT_camera,
    SUPERX_PT_motion_blur,
    SUPERX_PT_light_settings,
    SUPERX_PT_material_settings,
)


def register():
    for cls in classes:
        bpy.utils.register_class(cls)
    for panel in _compatible_panels():
        panel.COMPAT_ENGINES.add("SUPERX")


def unregister():
    for panel in _compatible_panels():
        panel.COMPAT_ENGINES.discard("SUPERX")
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)

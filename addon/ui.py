import bpy


class _SuperXPanel:
    bl_space_type = "PROPERTIES"
    bl_region_type = "WINDOW"
    bl_context = "render"
    COMPAT_ENGINES = {"SUPERX"}


class SUPERX_PT_device(_SuperXPanel, bpy.types.Panel):
    bl_label = "SuperX: Device & Performance"

    def draw(self, context):
        col = self.layout.column(align=True)
        s = context.scene
        col.prop(s, "superx_device")
        col.prop(s, "superx_gpu_backend")
        col.prop(s, "superx_use_gpu_if_available")
        col.prop(s, "superx_device_name")
        col.prop(s, "superx_tile_size")


class SUPERX_PT_sampling(_SuperXPanel, bpy.types.Panel):
    bl_label = "SuperX: Render Sampling"

    def draw(self, context):
        s = context.scene
        col = self.layout.column(align=True)
        col.prop(s, "superx_samples")
        col.prop(s, "superx_max_bounces")
        col.prop(s, "superx_min_bounces")
        col.prop(s, "superx_clamp_direct")
        col.prop(s, "superx_clamp_indirect")
        col.prop(s, "superx_seed")


class SUPERX_PT_output(_SuperXPanel, bpy.types.Panel):
    bl_label = "SuperX: Output & Color"

    def draw(self, context):
        s = context.scene
        col = self.layout.column(align=True)
        col.prop(s, "superx_resolution_x")
        col.prop(s, "superx_resolution_y")
        col.prop(s, "superx_resolution_percentage")
        col.prop(s, "superx_output_format")
        col.prop(s, "superx_mp4_frame_rate")
        col.prop(s, "superx_color_management")
        col.prop(s, "superx_exposure")
        col.prop(s, "superx_gamma")


class SUPERX_PT_passes(_SuperXPanel, bpy.types.Panel):
    bl_label = "SuperX: Passes"

    def draw(self, context):
        s = context.scene
        col = self.layout.column(align=True)
        col.prop(s, "superx_enable_background_light_pass")
        col.prop(s, "superx_background_light_strength")


class SUPERX_PT_motion_blur(_SuperXPanel, bpy.types.Panel):
    bl_label = "SuperX: Motion Blur"

    def draw(self, context):
        s = context.scene
        col = self.layout.column(align=True)
        col.prop(s, "superx_enable_motion_blur")
        col.prop(s, "superx_motion_blur_shutter")
        col.prop(s, "superx_motion_blur_samples")


class SUPERX_PT_denoise(_SuperXPanel, bpy.types.Panel):
    bl_label = "SuperX: Denoise"

    def draw(self, context):
        s = context.scene
        col = self.layout.column(align=True)
        col.prop(s, "superx_enable_denoise")
        col.prop(s, "superx_denoiser_strength")


class SUPERX_PT_grease_pencil(_SuperXPanel, bpy.types.Panel):
    bl_label = "SuperX: Grease Pencil"

    def draw(self, context):
        self.layout.prop(context.scene, "superx_enable_grease_pencil")


CLASSES = (
    SUPERX_PT_device,
    SUPERX_PT_sampling,
    SUPERX_PT_output,
    SUPERX_PT_passes,
    SUPERX_PT_motion_blur,
    SUPERX_PT_denoise,
    SUPERX_PT_grease_pencil,
)


def register():
    for cls in CLASSES:
        bpy.utils.register_class(cls)


def unregister():
    for cls in reversed(CLASSES):
        bpy.utils.unregister_class(cls)

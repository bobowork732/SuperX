import bpy


class SUPERX_PT_render_settings(bpy.types.Panel):
    bl_label = "SuperX"
    bl_space_type = "PROPERTIES"
    bl_region_type = "WINDOW"
    bl_context = "render"
    COMPAT_ENGINES = {"SUPERX"}

    def draw(self, context):
        layout = self.layout
        scene = context.scene
        settings = scene.superx

        layout.label(text="Owner: trd bobo")
        layout.prop(settings, "device")
        layout.prop(settings, "samples")
        layout.prop(settings, "max_bounces")
        layout.prop(settings, "seed")
        layout.operator("superx.convert_cycles_materials", icon="MATERIAL")

        if settings.last_status:
            layout.separator()
            layout.label(text=settings.last_status)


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


classes = (SUPERX_PT_render_settings,)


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

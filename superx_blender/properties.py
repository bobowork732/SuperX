import bpy


class SuperXSettings(bpy.types.PropertyGroup):
    device: bpy.props.EnumProperty(
        name="Device",
        description="Render device used by SuperX",
        items=[
            ("AUTO", "Auto", "Use CUDA when available, otherwise CPU"),
            ("CPU", "CPU", "Render on the CPU"),
            ("CUDA", "CUDA", "Render with the NVIDIA CUDA backend when available"),
        ],
        default="AUTO",
    )

    samples: bpy.props.IntProperty(name="Samples", default=64, min=1, max=16384)
    preview_samples: bpy.props.IntProperty(name="Preview Samples", default=16, min=1, max=1024)
    viewport_samples: bpy.props.IntProperty(name="Viewport Samples", default=32, min=1, max=4096)
    progressive_batch: bpy.props.IntProperty(name="Sample Batch", default=8, min=1, max=256)
    max_bounces: bpy.props.IntProperty(name="Max Bounces", default=6, min=1, max=128)
    transparent_bounces: bpy.props.IntProperty(name="Transparent Bounces", default=8, min=0, max=128)
    seed: bpy.props.IntProperty(name="Seed", default=1337, min=0, max=2147483647)
    pixel_filter_width: bpy.props.FloatProperty(name="Pixel Filter Width", default=1.0, min=0.1, max=4.0)
    adaptive_sampling: bpy.props.BoolProperty(name="Adaptive Sampling", default=True)
    adaptive_threshold: bpy.props.FloatProperty(name="Noise Threshold", default=0.02, min=0.0, max=1.0)

    denoise: bpy.props.BoolProperty(name="Denoise", default=True)
    denoise_preview: bpy.props.BoolProperty(name="Denoise Preview", default=True)
    denoise_strength: bpy.props.FloatProperty(name="Denoise Strength", default=0.55, min=0.0, max=1.0)
    denoise_passes: bpy.props.IntProperty(name="Denoise Passes", default=4, min=1, max=8)

    viewport_scale: bpy.props.FloatProperty(name="Viewport Scale", default=0.5, min=0.1, max=1.0)
    viewport_denoise: bpy.props.BoolProperty(name="Viewport Denoise", default=True)

    use_blender_resolution: bpy.props.BoolProperty(name="Use Blender Resolution", default=True)
    lock_camera_ratio: bpy.props.BoolProperty(name="Fixed Camera Ratio", default=True)
    use_render_border: bpy.props.BoolProperty(name="Use Render Border/Crop", default=True)

    motion_blur: bpy.props.BoolProperty(name="Motion Blur", default=False)
    shutter_open: bpy.props.FloatProperty(name="Shutter Open", default=-0.25, min=-2.0, max=2.0)
    shutter_close: bpy.props.FloatProperty(name="Shutter Close", default=0.25, min=-2.0, max=2.0)
    shutter_samples: bpy.props.IntProperty(name="Shutter Samples", default=4, min=1, max=32)

    tile_size: bpy.props.IntProperty(name="Tile Size", default=32, min=8, max=256)
    cpu_threads: bpy.props.IntProperty(name="CPU Threads", default=0, min=0, max=256)

    glow: bpy.props.BoolProperty(name="Glow", default=True)
    glow_strength: bpy.props.FloatProperty(name="Glow Strength", default=0.25, min=0.0, max=5.0)
    glow_radius: bpy.props.IntProperty(name="Glow Radius", default=3, min=1, max=16)

    current_sample: bpy.props.IntProperty(name="Current Sample", default=0, options={"HIDDEN"})
    target_samples: bpy.props.IntProperty(name="Target Samples", default=0, options={"HIDDEN"})
    owner: bpy.props.StringProperty(name="Owner", default="trd bobo", options={"HIDDEN"})
    last_status: bpy.props.StringProperty(name="Status", default="Ready", options={"HIDDEN"})


def _register_material_props():
    bpy.types.Material.superx_use_settings = bpy.props.BoolProperty(name="Use SuperX Settings", default=False)
    bpy.types.Material.superx_roughness = bpy.props.FloatProperty(name="Roughness", default=0.5, min=0.0, max=1.0)
    bpy.types.Material.superx_normal_strength = bpy.props.FloatProperty(name="Normal Strength", default=1.0, min=0.0, max=4.0)
    bpy.types.Material.superx_transmission = bpy.props.FloatProperty(name="Transmission", default=0.0, min=0.0, max=1.0)
    bpy.types.Material.superx_ior = bpy.props.FloatProperty(name="IOR", default=1.45, min=1.0, max=3.0)
    bpy.types.Material.superx_glass_roughness = bpy.props.FloatProperty(name="Glass Roughness", default=0.02, min=0.0, max=1.0)
    bpy.types.Material.superx_absorption_color = bpy.props.FloatVectorProperty(name="Absorption Color", subtype="COLOR", size=3, default=(1.0, 1.0, 1.0), min=0.0, max=1.0)
    bpy.types.Material.superx_absorption_distance = bpy.props.FloatProperty(name="Absorption Distance", default=5.0, min=0.001, max=1000.0)
    bpy.types.Material.superx_alpha_threshold = bpy.props.FloatProperty(name="Alpha Threshold", default=0.01, min=0.0, max=1.0)
    bpy.types.Material.superx_shadow_transparency = bpy.props.BoolProperty(name="Transparent Shadows", default=True)
    bpy.types.Material.superx_emission_strength = bpy.props.FloatProperty(name="Glow Strength", default=0.0, min=0.0, max=1000.0)
    bpy.types.Material.superx_glow_radius = bpy.props.FloatProperty(name="Glow Radius", default=3.0, min=0.0, max=64.0)
    bpy.types.Material.superx_sss_weight = bpy.props.FloatProperty(name="SSS Weight", default=0.0, min=0.0, max=1.0)
    bpy.types.Material.superx_sss_scale = bpy.props.FloatProperty(name="SSS Scale", default=1.0, min=0.0, max=100.0)
    bpy.types.Material.superx_sss_radius = bpy.props.FloatVectorProperty(name="SSS Radius", size=3, default=(1.0, 0.2, 0.1), min=0.0, max=100.0)
    bpy.types.Material.superx_sss_color = bpy.props.FloatVectorProperty(name="SSS Color", subtype="COLOR", size=3, default=(1.0, 0.8, 0.65), min=0.0, max=1.0)


def _unregister_material_props():
    for name in (
        "superx_use_settings",
        "superx_roughness",
        "superx_normal_strength",
        "superx_transmission",
        "superx_ior",
        "superx_glass_roughness",
        "superx_absorption_color",
        "superx_absorption_distance",
        "superx_alpha_threshold",
        "superx_shadow_transparency",
        "superx_emission_strength",
        "superx_glow_radius",
        "superx_sss_weight",
        "superx_sss_scale",
        "superx_sss_radius",
        "superx_sss_color",
    ):
        if hasattr(bpy.types.Material, name):
            delattr(bpy.types.Material, name)


def _register_light_props():
    bpy.types.Light.superx_samples = bpy.props.IntProperty(name="SuperX Samples", default=1, min=1, max=128)
    bpy.types.Light.superx_visible = bpy.props.BoolProperty(name="Visible to Camera", default=True)
    bpy.types.Light.superx_diffuse = bpy.props.BoolProperty(name="Diffuse", default=True)
    bpy.types.Light.superx_glossy = bpy.props.BoolProperty(name="Glossy", default=True)
    bpy.types.Light.superx_softness = bpy.props.FloatProperty(name="Softness", default=1.0, min=0.0, max=10.0)


def _unregister_light_props():
    for name in ("superx_samples", "superx_visible", "superx_diffuse", "superx_glossy", "superx_softness"):
        if hasattr(bpy.types.Light, name):
            delattr(bpy.types.Light, name)


classes = (SuperXSettings,)


def register():
    for cls in classes:
        bpy.utils.register_class(cls)
    bpy.types.Scene.superx = bpy.props.PointerProperty(type=SuperXSettings)
    _register_material_props()
    _register_light_props()


def unregister():
    _unregister_light_props()
    _unregister_material_props()
    if hasattr(bpy.types.Scene, "superx"):
        del bpy.types.Scene.superx
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)

import bpy


def _enum(items):
    return [(x, x.title(), "") for x in items]


PROPS = {
    "superx_device": bpy.props.EnumProperty(name="Device", items=_enum(["AUTO", "GPU", "CPU"]), default="AUTO"),
    "superx_gpu_backend": bpy.props.EnumProperty(name="GPU Backend", items=_enum(["CUDA", "OPTIX", "VULKAN", "METAL"]), default="CUDA"),
    "superx_samples": bpy.props.IntProperty(name="Samples", default=256, min=1, max=65536),
    "superx_tile_size": bpy.props.IntProperty(name="Tile Size", default=64, min=8, max=1024),
    "superx_resolution_x": bpy.props.IntProperty(name="Resolution X", default=1920, min=1),
    "superx_resolution_y": bpy.props.IntProperty(name="Resolution Y", default=1080, min=1),
    "superx_resolution_percentage": bpy.props.IntProperty(name="Resolution %", default=100, min=1, max=100),
    "superx_max_bounces": bpy.props.IntProperty(name="Max Bounces", default=8, min=0, max=64),
    "superx_min_bounces": bpy.props.IntProperty(name="Min Bounces", default=0, min=0, max=16),
    "superx_clamp_direct": bpy.props.FloatProperty(name="Clamp Direct", default=0.0, min=0.0),
    "superx_clamp_indirect": bpy.props.FloatProperty(name="Clamp Indirect", default=0.0, min=0.0),
    "superx_seed": bpy.props.IntProperty(name="Seed", default=0, min=0),
    "superx_enable_motion_blur": bpy.props.BoolProperty(name="Motion Blur", default=False),
    "superx_motion_blur_shutter": bpy.props.FloatProperty(name="Shutter", default=0.5, min=0.0, max=1.0),
    "superx_motion_blur_samples": bpy.props.IntProperty(name="Motion Samples", default=3, min=1, max=32),
    "superx_enable_denoise": bpy.props.BoolProperty(name="Denoise", default=True),
    "superx_denoiser_strength": bpy.props.FloatProperty(name="Denoiser Strength", default=0.75, min=0.0, max=1.0),
    "superx_enable_grease_pencil": bpy.props.BoolProperty(name="Grease Pencil", default=True),
    "superx_output_format": bpy.props.EnumProperty(name="Output Format", items=_enum(["PNG", "MP4"]), default="PNG"),
    "superx_mp4_frame_rate": bpy.props.IntProperty(name="MP4 Frame Rate", default=30, min=1, max=240),
    "superx_exposure": bpy.props.FloatProperty(name="Exposure", default=0.0, min=-20.0, max=20.0),
    "superx_gamma": bpy.props.FloatProperty(name="Gamma", default=1.0, min=0.1, max=4.0),
    "superx_color_management": bpy.props.EnumProperty(name="Color", items=_enum(["Filmic", "Linear", "sRGB", "ACES"]), default="Filmic"),
    "superx_enable_background_light_pass": bpy.props.BoolProperty(name="Background Light Pass", default=True),
    "superx_background_light_strength": bpy.props.FloatProperty(name="Background Light Strength", default=1.0, min=0.0),
    "superx_use_gpu_if_available": bpy.props.BoolProperty(name="Use GPU if available", default=True),
    "superx_device_name": bpy.props.StringProperty(name="Device Name", default="CUDA:0"),
    "superx_focal_length": bpy.props.FloatProperty(name="Focal Length", default=50.0, min=1.0),
    "superx_sensor_size": bpy.props.FloatProperty(name="Sensor Size", default=36.0, min=1.0),
}


def register():
    for name, prop in PROPS.items():
        setattr(bpy.types.Scene, name, prop)


def unregister():
    for name in PROPS:
        if hasattr(bpy.types.Scene, name):
            delattr(bpy.types.Scene, name)

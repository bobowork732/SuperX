import bpy


class SuperXSettings(bpy.types.PropertyGroup):
    device: bpy.props.EnumProperty(
        name="Device",
        description="Render device used by SuperX",
        items=[
            ("CPU", "CPU", "Render on the CPU"),
            ("CUDA", "CUDA", "Render with the NVIDIA CUDA backend when the native DLL is available"),
        ],
        default="CPU",
    )

    samples: bpy.props.IntProperty(
        name="Samples",
        description="Samples per pixel",
        default=32,
        min=1,
        max=4096,
    )

    max_bounces: bpy.props.IntProperty(
        name="Max Bounces",
        description="Maximum path depth",
        default=4,
        min=1,
        max=64,
    )

    seed: bpy.props.IntProperty(
        name="Seed",
        description="Random seed",
        default=1337,
        min=0,
        max=2147483647,
    )

    use_blender_resolution: bpy.props.BoolProperty(
        name="Use Blender Resolution",
        description="SuperX v0.2 always uses Blender render resolution",
        default=True,
        options={"HIDDEN"},
    )

    owner: bpy.props.StringProperty(
        name="Owner",
        default="trd bobo",
        options={"HIDDEN"},
    )

    last_status: bpy.props.StringProperty(
        name="Status",
        default="Ready",
        options={"HIDDEN"},
    )


classes = (SuperXSettings,)


def register():
    for cls in classes:
        bpy.utils.register_class(cls)
    bpy.types.Scene.superx = bpy.props.PointerProperty(type=SuperXSettings)


def unregister():
    if hasattr(bpy.types.Scene, "superx"):
        del bpy.types.Scene.superx
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)

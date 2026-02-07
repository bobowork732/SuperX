bl_info = {
    "name": "SuperX Render Engine",
    "author": "SuperX Contributors",
    "version": (0, 2, 0),
    "blender": (5, 0, 0),
    "location": "Render > Engine > SuperX",
    "description": "Hybrid ray/path tracing renderer with CPU/GPU backends",
    "category": "Render",
}

from . import engine, operator, settings, ui


def register():
    settings.register()
    operator.register()
    engine.register()
    ui.register()


def unregister():
    ui.unregister()
    engine.unregister()
    operator.unregister()
    settings.unregister()

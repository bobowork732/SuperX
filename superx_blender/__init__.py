bl_info = {
    "name": "SuperX v0.2",
    "author": "trd bobo",
    "version": (0, 2, 0),
    "blender": (5, 1, 0),
    "location": "Render Properties > Render Engine > SuperX",
    "description": "SuperX custom path tracing render engine",
    "category": "Render",
}

def register():
    from . import engine, material_convert, properties, ui

    properties.register()
    material_convert.register()
    engine.register()
    ui.register()


def unregister():
    from . import engine, material_convert, properties, ui

    ui.unregister()
    engine.unregister()
    material_convert.unregister()
    properties.unregister()

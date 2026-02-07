import bpy

from . import bindings


class SUPERX_OT_export_scene_bundle(bpy.types.Operator):
    bl_idname = "superx.export_scene_bundle"
    bl_label = "Export SuperX Scene Bundle"

    filepath: bpy.props.StringProperty(subtype="FILE_PATH")

    def execute(self, context):
        scene = context.scene
        data = {
            "camera": {
                "resolution_x": scene.superx_resolution_x,
                "resolution_y": scene.superx_resolution_y,
                "focal_length": scene.superx_focal_length,
                "sensor_size": scene.superx_sensor_size,
            }
        }
        bindings.export_scene_bundle(self.filepath, scene_data=data)
        self.report({"INFO"}, f"SuperX bundle exported to {self.filepath}")
        return {"FINISHED"}

    def invoke(self, context, _event):
        context.window_manager.fileselect_add(self)
        return {"RUNNING_MODAL"}


CLASSES = (SUPERX_OT_export_scene_bundle,)


def register():
    for cls in CLASSES:
        bpy.utils.register_class(cls)


def unregister():
    for cls in reversed(CLASSES):
        bpy.utils.unregister_class(cls)

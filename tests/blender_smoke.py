import math
import pathlib
import sys

import bpy


ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import superx_blender  # noqa: E402


def reset_scene():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete()


def create_scene():
    reset_scene()
    bpy.ops.mesh.primitive_plane_add(size=4.0, location=(0, 0, 0))
    plane = bpy.context.object
    plane.name = "SuperX Test Plane"
    mat = bpy.data.materials.new("SuperX Red Principled")
    mat.use_nodes = True
    principled = next(node for node in mat.node_tree.nodes if node.bl_idname == "ShaderNodeBsdfPrincipled")
    principled.inputs["Base Color"].default_value = (0.8, 0.15, 0.08, 1.0)
    principled.inputs["Roughness"].default_value = 0.55
    plane.data.materials.append(mat)

    bpy.ops.object.light_add(type="AREA", location=(0, -2.5, 3.0))
    area = bpy.context.object
    area.data.energy = 350
    area.data.size = 3

    bpy.ops.object.light_add(type="POINT", location=(2.0, 2.0, 2.0))
    point = bpy.context.object
    point.data.energy = 60

    bpy.ops.object.camera_add(location=(0, -5, 2.2), rotation=(math.radians(67), 0, 0))
    bpy.context.scene.camera = bpy.context.object

    scene = bpy.context.scene
    scene.render.engine = "SUPERX"
    scene.superx.device = "CPU"
    scene.superx.samples = 2
    scene.superx.max_bounces = 2
    scene.render.resolution_x = 96
    scene.render.resolution_y = 64
    scene.render.filepath = str(ROOT / "tests" / "superx_smoke.png")
    scene.render.image_settings.file_format = "PNG"


def main():
    superx_blender.register()
    create_scene()
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()

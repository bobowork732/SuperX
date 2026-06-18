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
    plane.name = "SuperX v0.3 Test Plane"
    mat = bpy.data.materials.new("SuperX v0.3 Glass Glow SSS")
    mat.use_nodes = True
    principled = next(node for node in mat.node_tree.nodes if node.bl_idname == "ShaderNodeBsdfPrincipled")
    principled.inputs["Base Color"].default_value = (0.8, 0.15, 0.08, 0.85)
    principled.inputs["Roughness"].default_value = 0.35
    principled.inputs["Alpha"].default_value = 0.85
    mat.superx_use_settings = True
    mat.superx_roughness = 0.35
    mat.superx_transmission = 0.2
    mat.superx_ior = 1.45
    mat.superx_glass_roughness = 0.04
    mat.superx_emission_strength = 0.1
    mat.superx_sss_weight = 0.15
    plane.data.materials.append(mat)

    bpy.ops.object.light_add(type="AREA", location=(0, -2.5, 3.0))
    area = bpy.context.object
    area.data.energy = 350
    area.data.size = 3
    area.data.superx_samples = 4
    area.data.superx_softness = 1.25

    bpy.ops.object.light_add(type="POINT", location=(2.0, 2.0, 2.0))
    point = bpy.context.object
    point.data.energy = 60
    point.data.superx_samples = 2

    bpy.ops.object.camera_add(location=(0, -5, 2.2), rotation=(math.radians(67), 0, 0))
    camera = bpy.context.object
    camera.data.dof.use_dof = True
    camera.data.dof.focus_distance = 5.0
    camera.data.dof.aperture_fstop = 5.6
    bpy.context.scene.camera = camera

    scene = bpy.context.scene
    scene.render.engine = "SUPERX"
    scene.superx.device = "CPU"
    scene.superx.samples = 4
    scene.superx.preview_samples = 2
    scene.superx.viewport_samples = 4
    scene.superx.progressive_batch = 2
    scene.superx.max_bounces = 3
    scene.superx.denoise = True
    scene.superx.motion_blur = True
    scene.superx.shutter_samples = 2
    scene.render.resolution_x = 96
    scene.render.resolution_y = 64
    scene.render.filepath = str(ROOT / "tests" / "superx_v03_smoke.png")
    scene.render.image_settings.file_format = "PNG"


def main():
    superx_blender.register()
    create_scene()
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()

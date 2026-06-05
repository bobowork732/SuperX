from __future__ import annotations

import math
from typing import Dict, Optional, Tuple

from .python_renderer import Camera, Light, Material, SceneData, Texture, Triangle, Vec3


def _vec3(value, default=(0.0, 0.0, 0.0)) -> Vec3:
    if value is None:
        return Vec3(*default)
    return Vec3(float(value[0]), float(value[1]), float(value[2]))


def _color3(value, default=(0.8, 0.8, 0.8)) -> Vec3:
    if value is None:
        return Vec3(*default)
    return Vec3(float(value[0]), float(value[1]), float(value[2]))


def _socket_value(node, names, default):
    for name in names:
        socket = node.inputs.get(name)
        if socket is not None:
            value = getattr(socket, "default_value", default)
            return value
    return default


def _linked_image(node, names):
    for name in names:
        socket = node.inputs.get(name)
        if socket is None or not socket.is_linked:
            continue
        link = socket.links[0]
        from_node = link.from_node
        if getattr(from_node, "bl_idname", "") == "ShaderNodeTexImage" and from_node.image:
            return from_node.image
    return None


def _find_principled(material):
    if not material or not material.use_nodes or not material.node_tree:
        return None
    for node in material.node_tree.nodes:
        if getattr(node, "bl_idname", "") == "ShaderNodeBsdfPrincipled":
            return node
    return None


def _image_to_texture(scene_data: SceneData, image, texture_cache: Dict[str, int]) -> Optional[int]:
    if image is None:
        return None
    key = image.name_full
    if key in texture_cache:
        return texture_cache[key]
    try:
        width, height = int(image.size[0]), int(image.size[1])
        channels = int(getattr(image, "channels", 4) or 4)
        pixels = tuple(float(v) for v in image.pixels[:])
        color_space = getattr(getattr(image, "colorspace_settings", None), "name", "sRGB")
    except Exception:
        return None
    index = len(scene_data.textures)
    scene_data.textures.append(Texture(image.name, width, height, channels, pixels, color_space))
    texture_cache[key] = index
    return index


def _convert_material(scene_data: SceneData, material, texture_cache: Dict[str, int]) -> int:
    if material is None:
        return 0

    principled = _find_principled(material)
    if principled is None:
        diffuse = getattr(material, "diffuse_color", (0.8, 0.8, 0.8, 1.0))
        mat = Material(
            name=material.name,
            base_color=_color3(diffuse),
            alpha=float(diffuse[3]) if len(diffuse) > 3 else 1.0,
        )
    else:
        base_value = _socket_value(principled, ("Base Color",), (0.8, 0.8, 0.8, 1.0))
        emission_value = _socket_value(principled, ("Emission Color", "Emission"), (0.0, 0.0, 0.0, 1.0))
        emission_strength = _socket_value(principled, ("Emission Strength",), 0.0)
        alpha = _socket_value(principled, ("Alpha",), 1.0)
        mat = Material(
            name=material.name,
            base_color=_color3(base_value),
            metallic=float(_socket_value(principled, ("Metallic",), 0.0)),
            roughness=float(_socket_value(principled, ("Roughness",), 0.5)),
            alpha=float(alpha),
            emission_color=_color3(emission_value, (0.0, 0.0, 0.0)),
            emission_strength=float(emission_strength),
            base_color_texture=_image_to_texture(scene_data, _linked_image(principled, ("Base Color",)), texture_cache),
            normal_texture=_image_to_texture(scene_data, _linked_image(principled, ("Normal",)), texture_cache),
        )

    index = len(scene_data.materials)
    scene_data.materials.append(mat)
    return index


def _camera_from_blender(scene) -> Optional[Camera]:
    camera_object = scene.camera
    if camera_object is None:
        return None
    matrix = camera_object.matrix_world
    quat = matrix.to_quaternion()
    origin = _vec3(matrix.translation)
    forward = _vec3(quat @ __import__("mathutils").Vector((0.0, 0.0, -1.0))).normalized()
    right = _vec3(quat @ __import__("mathutils").Vector((1.0, 0.0, 0.0))).normalized()
    up = _vec3(quat @ __import__("mathutils").Vector((0.0, 1.0, 0.0))).normalized()
    fov_y = float(getattr(camera_object.data, "angle_y", getattr(camera_object.data, "angle", math.radians(50.0))))
    return Camera(origin=origin, forward=forward, right=right, up=up, fov_y=fov_y)


def _light_from_object(obj) -> Light:
    data = obj.data
    matrix = obj.matrix_world
    quat = matrix.to_quaternion()
    direction = _vec3(quat @ __import__("mathutils").Vector((0.0, 0.0, -1.0))).normalized()
    kind = getattr(data, "type", "POINT")
    color = _color3(getattr(data, "color", (1.0, 1.0, 1.0)))
    energy = float(getattr(data, "energy", 10.0))
    return Light(
        type=kind,
        color=color,
        energy=energy,
        position=_vec3(matrix.translation),
        direction=direction,
        size=float(getattr(data, "size", 1.0)),
        size_y=float(getattr(data, "size_y", getattr(data, "size", 1.0))),
        spot_angle=float(getattr(data, "spot_size", math.radians(45.0))),
        spot_blend=float(getattr(data, "spot_blend", 0.15)),
    )


def _safe_normal(loop, normal_matrix) -> Vec3:
    try:
        return _vec3(normal_matrix @ loop.normal).normalized()
    except Exception:
        return Vec3(0.0, 0.0, 1.0)


def export_scene(depsgraph) -> SceneData:
    scene = depsgraph.scene
    scene_data = SceneData()
    scene_data.camera = _camera_from_blender(scene)

    world = getattr(scene, "world", None)
    if world is not None:
        scene_data.world_color = _color3(getattr(world, "color", (0.02, 0.025, 0.03)))

    material_cache: Dict[str, int] = {}
    texture_cache: Dict[str, int] = {}

    for obj in scene.objects:
        if getattr(obj, "type", "") == "LIGHT":
            scene_data.lights.append(_light_from_object(obj))

    default_material_index = 0
    for instance in depsgraph.object_instances:
        obj = instance.object
        if getattr(obj, "type", "") != "MESH":
            continue

        eval_obj = obj.evaluated_get(depsgraph)
        mesh = eval_obj.to_mesh()
        if mesh is None:
            continue

        try:
            mesh.calc_loop_triangles()
            matrix = instance.matrix_world.copy()
            normal_matrix = matrix.to_3x3().inverted().transposed()
            uv_layer = mesh.uv_layers.active.data if mesh.uv_layers.active else None

            object_materials = []
            for mat in mesh.materials:
                if mat is None:
                    object_materials.append(default_material_index)
                    continue
                key = mat.name_full
                if key not in material_cache:
                    material_cache[key] = _convert_material(scene_data, mat, texture_cache)
                object_materials.append(material_cache[key])

            if not object_materials:
                object_materials.append(default_material_index)

            for loop_tri in mesh.loop_triangles:
                vertex_indices = loop_tri.vertices
                loop_indices = loop_tri.loops
                verts = [mesh.vertices[i] for i in vertex_indices]
                loops = [mesh.loops[i] for i in loop_indices]
                points = [_vec3(matrix @ vert.co) for vert in verts]
                normals = [_safe_normal(loop, normal_matrix) for loop in loops]
                if uv_layer:
                    uvs = [tuple(float(v) for v in uv_layer[i].uv) for i in loop_indices]
                else:
                    uvs = [(0.0, 0.0), (0.0, 0.0), (0.0, 0.0)]
                polygon = mesh.polygons[loop_tri.polygon_index]
                material_index = object_materials[min(polygon.material_index, len(object_materials) - 1)]
                scene_data.triangles.append(
                    Triangle(
                        points[0],
                        points[1],
                        points[2],
                        normals[0],
                        normals[1],
                        normals[2],
                        uvs[0],
                        uvs[1],
                        uvs[2],
                        material_index,
                    )
                )
        finally:
            eval_obj.to_mesh_clear()

    return scene_data

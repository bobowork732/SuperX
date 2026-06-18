import bpy


def _find_principled(material):
    if not material or not material.use_nodes or not material.node_tree:
        return None
    for node in material.node_tree.nodes:
        if getattr(node, "bl_idname", "") == "ShaderNodeBsdfPrincipled":
            return node
    return None


def _socket_default(node, names, fallback):
    if isinstance(names, str):
        names = (names,)
    for name in names:
        socket = node.inputs.get(name)
        if socket is not None:
            return getattr(socket, "default_value", fallback)
    return fallback


class SUPERX_OT_convert_cycles_materials(bpy.types.Operator):
    bl_idname = "superx.convert_cycles_materials"
    bl_label = "Convert Cycles Materials to SuperX"
    bl_description = "Store a SuperX-compatible material subset from Cycles Principled BSDF nodes"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        converted = 0
        skipped = 0
        for material in bpy.data.materials:
            node = _find_principled(material)
            if node is None:
                skipped += 1
                continue

            base = _socket_default(node, "Base Color", (0.8, 0.8, 0.8, 1.0))
            emission = _socket_default(node, ("Emission Color", "Emission"), (0.0, 0.0, 0.0, 1.0))
            material["superx_use_settings"] = True
            material["superx_base_color"] = [float(base[0]), float(base[1]), float(base[2]), float(base[3])]
            material["superx_metallic"] = float(_socket_default(node, "Metallic", 0.0))
            material["superx_roughness"] = float(_socket_default(node, "Roughness", 0.5))
            material["superx_alpha"] = float(_socket_default(node, "Alpha", 1.0))
            material["superx_emission_color"] = [float(emission[0]), float(emission[1]), float(emission[2])]
            material["superx_emission_strength"] = float(_socket_default(node, "Emission Strength", 0.0))
            material["superx_transmission"] = float(_socket_default(node, ("Transmission Weight", "Transmission"), 0.0))
            material["superx_ior"] = float(_socket_default(node, "IOR", 1.45))
            material["superx_glass_roughness"] = float(_socket_default(node, "Roughness", 0.02))
            material["superx_version"] = "0.3"
            converted += 1

        context.scene.superx.last_status = f"Converted {converted} material(s), skipped {skipped}"
        self.report({"INFO"}, context.scene.superx.last_status)
        return {"FINISHED"}


classes = (SUPERX_OT_convert_cycles_materials,)


def register():
    for cls in classes:
        bpy.utils.register_class(cls)


def unregister():
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)

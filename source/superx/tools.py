from __future__ import annotations

from dataclasses import dataclass

from .core import MeshObject, Vec3


@dataclass
class TransformTool:
    """Simple transform manipulator for scene objects."""

    pivot: Vec3 = (0.0, 0.0, 0.0)

    def move(self, obj: MeshObject, delta: Vec3) -> None:
        obj.transform.translate(delta)

    def rotate(self, obj: MeshObject, delta_euler: Vec3) -> None:
        obj.transform.rotate(delta_euler)

    def scale(self, obj: MeshObject, delta_scale: Vec3) -> None:
        obj.transform.rescale(delta_scale)

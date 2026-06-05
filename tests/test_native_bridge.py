import math
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from superx_blender.native_bridge import NativeUnavailable, try_create_bridge  # noqa: E402
from superx_blender.python_renderer import (  # noqa: E402
    Camera,
    Light,
    Material,
    RenderSettings,
    SceneData,
    Triangle,
    Vec3,
)


class NativeBridgeTests(unittest.TestCase):
    def test_native_cpu_dll_renders_when_available(self):
        dll = ROOT / "superx_blender" / "superx_native.dll"
        if not dll.exists():
            self.skipTest("superx_native.dll is not built")

        scene = SceneData()
        scene.camera = Camera(Vec3(0, 0, 3), Vec3(0, 0, -1), Vec3(1, 0, 0), Vec3(0, 1, 0), math.radians(45))
        scene.materials = [Material(base_color=Vec3(0.8, 0.2, 0.1))]
        scene.triangles = [
            Triangle(
                Vec3(-1, -1, 0),
                Vec3(1, -1, 0),
                Vec3(0, 1, 0),
                Vec3(0, 0, 1),
                Vec3(0, 0, 1),
                Vec3(0, 0, 1),
            )
        ]
        scene.lights = [Light(type="POINT", position=Vec3(0, 0, 2), energy=30)]

        try:
            with try_create_bridge() as bridge:
                pixels = bridge.render(scene, RenderSettings(8, 8, 2, 2, 5), "CPU", 1)
        except NativeUnavailable as exc:
            self.fail(f"Native DLL exists but could not render: {exc}")

        self.assertEqual(len(pixels), 64)
        self.assertGreater(max(sum(px[:3]) for px in pixels), 0.05)


if __name__ == "__main__":
    unittest.main()

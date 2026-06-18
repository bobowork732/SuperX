import math
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from superx_blender.denoiser import apply_glow, denoise_pixels  # noqa: E402
from superx_blender.native_bridge import NativeUnavailable, try_create_bridge  # noqa: E402
from superx_blender.python_renderer import (  # noqa: E402
    Camera,
    Light,
    Material,
    RenderSettings,
    SceneData,
    Texture,
    Triangle,
    Vec3,
    render_scene,
)


def simple_scene(material):
    scene = SceneData()
    scene.camera = Camera(Vec3(0, 0, 3), Vec3(0, 0, -1), Vec3(1, 0, 0), Vec3(0, 1, 0), math.radians(45))
    scene.materials = [material]
    scene.triangles = [
        Triangle(
            Vec3(-1, -1, 0),
            Vec3(1, -1, 0),
            Vec3(0, 1, 0),
            Vec3(0, 0, 1),
            Vec3(0, 0, 1),
            Vec3(0, 0, 1),
            (0, 0),
            (1, 0),
            (0.5, 1),
        )
    ]
    scene.lights = [Light(type="POINT", position=Vec3(0, 0, 2), energy=30)]
    return scene


class SuperXV03FeatureTests(unittest.TestCase):
    def test_denoise_and_glow_keep_frame_shape(self):
        pixels = [[0.0, 0.0, 0.0, 1.0], [3.0, 2.0, 1.0, 1.0], [0.1, 0.1, 0.1, 1.0], [0.2, 0.2, 0.2, 1.0]]
        denoised = denoise_pixels(pixels, 2, 2, strength=0.5, passes=2)
        glowed = apply_glow(denoised, 2, 2, strength=0.5, radius=1)
        self.assertEqual(len(glowed), 4)
        self.assertTrue(all(len(px) == 4 for px in glowed))

    def test_normal_map_texture_path_renders(self):
        mat = Material(base_color=Vec3(0.8, 0.2, 0.1), normal_texture=0, normal_strength=1.0)
        scene = simple_scene(mat)
        scene.textures.append(Texture("flat normal", 1, 1, 3, [0.5, 0.5, 1.0], "Non-Color"))
        pixels = render_scene(scene, RenderSettings(8, 8, 1, 2, 3))
        self.assertGreater(max(sum(px[:3]) for px in pixels), 0.05)

    def test_glass_transparent_sss_settings_render(self):
        mat = Material(
            base_color=Vec3(0.8, 0.9, 1.0),
            alpha=0.75,
            transmission=0.35,
            ior=1.45,
            glass_roughness=0.05,
            sss_weight=0.2,
            emission_color=Vec3(0.1, 0.2, 1.0),
            emission_strength=0.1,
        )
        scene = simple_scene(mat)
        pixels = render_scene(scene, RenderSettings(8, 8, 2, 3, 5, denoise=True, glow=True))
        self.assertEqual(len(pixels), 64)
        self.assertGreater(max(sum(px[:3]) for px in pixels), 0.05)

    def test_native_progressive_bridge(self):
        dll = ROOT / "superx_blender" / "superx_native.dll"
        if not dll.exists():
            self.skipTest("superx_native.dll is not built")
        scene = simple_scene(Material(base_color=Vec3(0.8, 0.2, 0.1)))
        try:
            with try_create_bridge() as bridge:
                updates = list(bridge.render_progressive(scene, RenderSettings(8, 8, 4, 2, 9), "CPU", 1, 2))
        except NativeUnavailable as exc:
            self.fail(f"Native progressive bridge failed: {exc}")
        self.assertEqual(updates[-1][0], 4)
        self.assertEqual(updates[-1][1], 4)
        self.assertEqual(len(updates[-1][2]), 64)


if __name__ == "__main__":
    unittest.main()

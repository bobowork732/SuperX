import math
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from superx_blender.python_renderer import (  # noqa: E402
    Camera,
    Light,
    Material,
    RenderSettings,
    SceneData,
    Triangle,
    Vec3,
    intersect_scene,
    render_scene,
    to_blender_rect,
)


class PythonRendererTests(unittest.TestCase):
    def test_ray_triangle_intersection(self):
        scene = SceneData()
        scene.triangles.append(
            Triangle(
                Vec3(-1, -1, 0),
                Vec3(1, -1, 0),
                Vec3(0, 1, 0),
                Vec3(0, 0, 1),
                Vec3(0, 0, 1),
                Vec3(0, 0, 1),
            )
        )
        from superx_blender.python_renderer import Ray

        hit = intersect_scene(scene, Ray(Vec3(0, 0, 2), Vec3(0, 0, -1)))
        self.assertIsNotNone(hit)
        self.assertAlmostEqual(hit.t, 2.0)

    def test_to_blender_rect_flips_rows(self):
        pixels = [
            [1, 0, 0, 1],
            [0, 1, 0, 1],
            [0, 0, 1, 1],
            [1, 1, 1, 1],
        ]
        rect = to_blender_rect(pixels, 2, 2)
        self.assertEqual(rect[0], [0.0, 0.0, 1.0, 1.0])
        self.assertEqual(rect[1], [1.0, 1.0, 1.0, 1.0])
        self.assertEqual(rect[2], [1.0, 0.0, 0.0, 1.0])

    def test_simple_lit_triangle_renders_non_black(self):
        scene = SceneData()
        scene.camera = Camera(
            origin=Vec3(0, 0, 3),
            forward=Vec3(0, 0, -1),
            right=Vec3(1, 0, 0),
            up=Vec3(0, 1, 0),
            fov_y=math.radians(45),
        )
        scene.materials = [Material(base_color=Vec3(0.9, 0.2, 0.1))]
        scene.triangles.append(
            Triangle(
                Vec3(-1, -1, 0),
                Vec3(1, -1, 0),
                Vec3(0, 1, 0),
                Vec3(0, 0, 1),
                Vec3(0, 0, 1),
                Vec3(0, 0, 1),
            )
        )
        scene.lights.append(Light(type="POINT", position=Vec3(0, 0, 2), energy=30.0))
        pixels = render_scene(scene, RenderSettings(width=8, height=8, samples=1, max_bounces=1, seed=1))
        self.assertGreater(max(px[0] + px[1] + px[2] for px in pixels), 0.05)


if __name__ == "__main__":
    unittest.main()

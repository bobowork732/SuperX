import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from source.superx.core import (
    AreaLight,
    CameraShot,
    ObjectAnimation,
    PathTracer,
    PointLight,
    Scene,
    SpotLight,
    SunLight,
    Transform,
)
from source.superx.io import AssetLoader, TBASBridge
from source.superx.tools import TransformTool


def build_example_scene() -> Scene:
    scene = Scene(name="SuperX Example Scene")
    loader = AssetLoader()

    obj_path = ROOT / "assets/examples/cube.obj"
    if obj_path.exists():
        cube = loader.load_obj(obj_path)
        TransformTool().move(cube, (0.0, 0.5, 0.0))
        scene.add_object(cube)

    scene.point_lights.append(PointLight())
    scene.spot_lights.append(SpotLight())
    scene.sun_lights.append(SunLight())
    scene.area_lights.append(AreaLight())
    scene.timeline.add_shot(
        CameraShot(
            name="Opening",
            frame_start=1,
            frame_end=72,
            camera_transform=Transform(location=(0.0, 1.5, 6.0)),
        )
    )

    # optional animation metadata
    fbx_path = ROOT / "assets/examples/walk_cycle.fbx"
    if fbx_path.exists():
        clip = loader.load_fbx_animation(fbx_path)
        anim = ObjectAnimation(object_name="cube")
        anim.add_keyframe(1, Transform(location=(0.0, 0.5, 0.0)))
        anim.add_keyframe(clip["frame_count"], Transform(location=(2.0, 0.5, 0.0)))
        scene.add_animation(anim)

    return scene


def main() -> None:
    scene = build_example_scene()
    scene.camera.move((0.0, 0.2, -0.5))

    tracer = PathTracer(scene)
    tracer.render_to_ppm(ROOT / "assets/examples/render.ppm", 64, 48, use_gpu=True)

    output_path = ROOT / "assets/examples/example_scene.superx.json"
    scene.save(output_path)
    _loaded = Scene.load(output_path)

    link = TBASBridge()
    print(link.connect_local())
    print(link.push_scene(scene))
    print(f"Scene saved to {output_path}")


if __name__ == "__main__":
    main()

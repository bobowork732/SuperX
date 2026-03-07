import pytest
from pathlib import Path

from source.superx.core import (
    AreaLight,
    CameraShot,
    Material,
    MeshObject,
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


def test_obj_load_scene_save_and_reload(tmp_path: Path):
    mtl_file = tmp_path / "tri.mtl"
    mtl_file.write_text("newmtl Demo\nKd 0.4 0.3 0.2\n", encoding="utf-8")
    obj_file = tmp_path / "tri.obj"
    obj_file.write_text(
        "mtllib tri.mtl\nv 0 0 0\nv 1 0 0\nv 0 1 0\nf 1 2 3\n",
        encoding="utf-8",
    )

    loader = AssetLoader()
    obj = loader.load_obj(obj_file)
    TransformTool().move(obj, (0.0, 1.0, 0.0))

    scene = Scene(name="test")
    scene.add_object(obj)
    scene.sun_lights.append(SunLight())
    scene.timeline.add_shot(CameraShot("A", 1, 10, Transform(location=(1, 2, 3))))

    anim = ObjectAnimation(object_name=obj.name)
    anim.add_keyframe(1, Transform(location=(0.0, 1.0, 0.0)))
    scene.add_animation(anim)

    out = tmp_path / "scene.json"
    scene.save(out)
    loaded = Scene.load(out)

    assert len(obj.vertices) == 3
    assert len(obj.indices) == 1
    assert obj.material.name == "Demo"
    assert loaded.name == "test"




def test_obj_quad_face_triangulates_to_two_triangles(tmp_path: Path):
    obj_file = tmp_path / "quad.obj"
    obj_file.write_text(
        "v 0 0 0\n"
        "v 1 0 0\n"
        "v 1 1 0\n"
        "v 0 1 0\n"
        "f 1 2 3 4\n",
        encoding="utf-8",
    )

    obj = AssetLoader().load_obj(obj_file)

    assert len(obj.indices) == 2
    assert obj.indices[0] == (0, 1, 2)
    assert obj.indices[1] == (0, 2, 3)

def test_scene_round_trip_preserves_serialized_fields(tmp_path: Path):
    scene = Scene(name="roundtrip")
    scene.camera.transform = Transform(
        location=(5.0, 6.0, 7.0),
        rotation_euler=(0.1, 0.2, 0.3),
        scale=(1.0, 1.0, 1.0),
    )
    scene.camera.fov_degrees = 75.0

    scene.timeline.start_frame = 10
    scene.timeline.end_frame = 150
    scene.timeline.fps = 30
    scene.timeline.add_shot(
        CameraShot(
            "Shot1",
            10,
            40,
            Transform(location=(2.0, 3.0, 4.0), rotation_euler=(0.0, 0.5, 0.0)),
        )
    )

    mesh = MeshObject(
        name="Quad",
        vertices=[(0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (1.0, 1.0, 0.0)],
        indices=[(0, 1, 2)],
        transform=Transform(location=(1.0, 2.0, 3.0), rotation_euler=(0.2, 0.1, 0.0)),
        material=Material(
            name="DemoMat",
            albedo=(0.25, 0.5, 0.75),
            roughness=0.33,
            metallic=0.88,
            texture_path="/tmp/demo.png",
        ),
    )
    scene.add_object(mesh)

    anim = ObjectAnimation(object_name="Quad")
    anim.add_keyframe(24, Transform(location=(9.0, 8.0, 7.0), rotation_euler=(0.0, 1.0, 0.0)))
    scene.add_animation(anim)

    scene.point_lights.append(PointLight(color=(1.0, 0.1, 0.1), intensity=2.0, position=(1.0, 2.0, 3.0)))
    scene.spot_lights.append(
        SpotLight(
            color=(0.1, 1.0, 0.1),
            intensity=3.0,
            position=(4.0, 5.0, 6.0),
            direction=(-1.0, -1.0, 0.0),
            angle_degrees=40.0,
        )
    )
    scene.sun_lights.append(SunLight(color=(0.5, 0.5, 0.5), intensity=4.0, direction=(-0.5, -1.0, 0.0)))
    scene.area_lights.append(
        AreaLight(color=(0.1, 0.1, 1.0), intensity=5.0, position=(7.0, 8.0, 9.0), size=(2.0, 3.0, 0.2))
    )

    out = tmp_path / "full_scene.json"
    scene.save(out)
    loaded = Scene.load(out)

    assert loaded.name == "roundtrip"
    assert isinstance(loaded.camera.transform.location, tuple)
    assert loaded.camera.transform.location == (5.0, 6.0, 7.0)
    assert loaded.camera.fov_degrees == 75.0

    assert loaded.timeline.start_frame == 10
    assert loaded.timeline.end_frame == 150
    assert loaded.timeline.fps == 30
    assert len(loaded.timeline.shots) == 1
    assert loaded.timeline.shots[0].name == "Shot1"
    assert isinstance(loaded.timeline.shots[0].camera_transform.location, tuple)

    assert len(loaded.objects) == 1
    assert loaded.objects[0].name == "Quad"
    assert loaded.objects[0].material.name == "DemoMat"
    assert loaded.objects[0].material.albedo == (0.25, 0.5, 0.75)
    assert isinstance(loaded.objects[0].vertices[0], tuple)
    assert isinstance(loaded.objects[0].indices[0], tuple)

    assert len(loaded.animations) == 1
    assert loaded.animations[0].object_name == "Quad"
    assert loaded.animations[0].keyframes[0].frame == 24
    assert isinstance(loaded.animations[0].keyframes[0].transform.location, tuple)

    assert len(loaded.point_lights) == 1
    assert loaded.point_lights[0].position == (1.0, 2.0, 3.0)
    assert len(loaded.spot_lights) == 1
    assert loaded.spot_lights[0].direction == (-1.0, -1.0, 0.0)
    assert len(loaded.sun_lights) == 1
    assert loaded.sun_lights[0].direction == (-0.5, -1.0, 0.0)
    assert len(loaded.area_lights) == 1
    assert loaded.area_lights[0].size == (2.0, 3.0, 0.2)




def test_fbx_loader_errors_and_mock_parser(tmp_path: Path):
    loader = AssetLoader()

    with pytest.raises(FileNotFoundError):
        loader.load_fbx_animation(tmp_path / "missing.fbx")

    not_fbx = tmp_path / "clip.txt"
    not_fbx.write_text("FrameCount=10", encoding="utf-8")
    with pytest.raises(ValueError):
        loader.load_fbx_animation(not_fbx)

    fbx = tmp_path / "sample.fbx"
    fbx.write_bytes(b"\x00FBXHeader\nFrameCount: 77\n")
    clip = loader.load_fbx_animation(fbx)

    assert clip["frame_count"] == 77
    assert clip["parser"] == "mock-text"



def test_tbas_local_connection_rules():
    local = TBASBridge(endpoint="ws://localhost:7100/live")
    assert "local live link" in local.connect_local()

    remote = TBASBridge(endpoint="ws://example.com:7100/live")
    with pytest.raises(ValueError):
        remote.connect_local()

def test_renderer_fbx_and_tbas_bridge(tmp_path: Path):
    scene = Scene(name="render")
    scene.sun_lights.append(SunLight(intensity=3.0))

    frame = PathTracer(scene).render(8, 8, use_gpu=False)
    ppm = tmp_path / "frame.ppm"
    PathTracer(scene).render_to_ppm(ppm, 8, 8)

    fbx = tmp_path / "clip.fbx"
    fbx.write_text("FrameCount=64", encoding="utf-8")
    clip = AssetLoader().load_fbx_animation(fbx)

    bridge = TBASBridge()
    assert len(frame) == 8
    assert ppm.exists()
    assert clip["frame_count"] == 64
    assert "TBAS" in bridge.connect_live()

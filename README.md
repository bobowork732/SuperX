# SuperX

SuperX is a custom path tracing render engine scaffold with:

- Spot, sun, point, and area lights.
- CPU rendering with optional GPU rendering via CuPy.
- OBJ loading with `.mtl` material support.
- FBX animation metadata loading.
- Texture/material auto-link when importing 3D objects.
- Camera movement, camera shots, timeline, and object keyframe animation.
- Scene creation, save, and load support.
- PPM frame export from the path tracer.
- Live link bridge stub for **Trd Bobo Animation Studio (TBAS)**.
- Transform tool primitives (move/rotate/scale).
- App theme config with rounded dark-blue UI values.

## Project layout

- `source/` – render engine source.
- `app/` – app entrypoints and UI assets.
- `test/` – automated tests.

## Run example

```bash
python app/main.py
```

Outputs:
- `assets/examples/example_scene.superx.json`
- `assets/examples/render.ppm`

## Run tests

```bash
pytest -q
```

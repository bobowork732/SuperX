# SuperX Render Engine v0.2

SuperX is a Blender 5.0+ render engine prototype that combines a Python addon frontend with a C++ backend implementing hybrid ray/path tracing scaffolding.

## Features in this scaffold

- Blender addon registration for `SUPERX` render engine.
- UI panels for device, sampling, motion blur, denoise, output, grease pencil, and passes including **Background Light**.
- Python job-control API surface:
  - `start_render(scene, frame, config)`
  - `update_progress(job_id, callback)`
  - `cancel_render(job_id)`
  - `export_scene_bundle(filepath)`
  - `set_device(device, backend)`
- C++ renderer skeleton:
  - Integrator placeholders for path tracing and ray tracing.
  - Scene loader placeholder for mesh/material/texture bundle loading.
  - Light model structs for point/sun/area/spot.
  - Output writer placeholders for PNG/MP4.
- New pass support: `Background Light` in config and buffers.

## Directory layout

- `addon/` Blender integration.
- `src/` C++ source (`.cc`/`.hh`).
- `shaders/` built-in and custom shader definitions.
- `third_party/denoiser/` denoiser integration placeholder.
- `examples/` sample scene config.

## Build

```bash
./build_native.sh
```

Windows:

```bat
build_native.bat
```

## CMake target outputs

- `superx_core` static/shared library (depending on generator settings).
- `superx_cli` sample executable.

## Example render configuration

```json
{
  "device": "GPU",
  "gpu_backend": "CUDA",
  "resolution_x": 1920,
  "resolution_y": 1080,
  "resolution_percentage": 100,
  "samples_per_pixel": 512,
  "max_bounces": 8,
  "enable_motion_blur": true,
  "motion_blur_shutter": 0.5,
  "enable_denoise": true,
  "denoiser_strength": 0.75,
  "enable_background_light_pass": true,
  "output_format": "MP4",
  "mp4_frame_rate": 30,
  "color_management": "Filmic"
}
```

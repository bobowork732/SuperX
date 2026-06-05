# SuperX v0.2

SuperX is a personal Blender render engine owned by **trd bobo**. Version 0.2 is an installable Blender add-on with a native C/C++ renderer interface and a built-in Python CPU fallback renderer so the engine remains usable while the Windows/CUDA toolchain is being configured.

## What Works in v0.2

- Registers `SuperX` as a Blender render engine.
- Uses Blender resolution, frame range, output paths, PNG/MP4 encoding, and color management.
- Renders still images and animation frames through Blender's render pipeline.
- Exposes SuperX settings for device, samples, max bounces, and seed.
- Exports real evaluated mesh triangles, UVs, normals, cameras, lights, image textures, and materials.
- Supports sun, point, spot, and area lights.
- Converts a practical Principled BSDF subset from Cycles materials.
- Fixes framebuffer orientation before writing to Blender.
- Includes native C ABI, C++ renderer sources, C++ shader folder, and CUDA backend stub.

## Current Toolchain Note

This machine has an NVIDIA RTX 3060 and a CUDA-capable driver, but `cmake`, `cl`, and `nvcc` were not on PATH during implementation. The add-on therefore falls back to the Python CPU renderer until `superx_native.dll` is built.

## Install in Blender

1. Open Blender 5.1.
2. Go to `Edit > Preferences > Add-ons`.
3. Use `Install...` and select the `superx_blender` folder or a zip containing it.
4. Enable `SuperX v0.2`.
5. In Render Properties, set Render Engine to `SuperX`.

For local development, you can also copy or symlink `superx_blender` into Blender's add-ons folder.

## Build Native Renderer

Install Visual Studio Build Tools, CMake, and CUDA Toolkit first. Then:

```powershell
cmake -S . -B build -DSUPERX_ENABLE_CUDA=ON
cmake --build build --config Release
```

Copy the resulting `superx_native.dll` next to `superx_blender/native_bridge.py`, or set `SUPERX_NATIVE_DLL` to the full DLL path before starting Blender.

## Project Layout

- `superx_blender/` - Blender add-on, UI, exporter, material conversion, Python fallback renderer.
- `native/src/` - C ABI, scene parsing, renderer core, BVH, CPU device.
- `native/shaders/` - SuperX compiled shader/material/light modules as `.cc` and `.hh`.
- `native/cuda/` - CUDA backend entry points.
- `tests/` - Python unit tests and Blender smoke-test scripts.

## Limits in v0.2

Interactive viewport rendering, volumes, hair, displacement, full Cycles node parity, HIP/Metal/Vulkan, denoising, and production-grade GPU kernels are intentionally left for later versions.

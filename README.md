# SuperX v0.3

SuperX is a personal Blender render engine owned by **trd bobo**. Version 0.3 upgrades the v0.2 add-on into a progressive path-tracing prototype with richer material controls, built-in denoising, motion blur settings, viewport hooks, a native progressive C ABI, and a cleaner CPU/CUDA backend split.

## What Works in v0.3

- Registers `SuperX` as a Blender render engine.
- Preserves v0.2 while shipping as a separate `SuperX-v0.3` project.
- Uses Blender resolution, camera, frame range, PNG/MP4 output, color management, and audio muxing.
- Exposes grouped render settings for device, samples, denoise, viewport, camera, motion blur, and status.
- Shows progressive sample status while rendering.
- Supports anti-aliased sampling through jittered sampling and pixel filter width.
- Exports evaluated meshes, UVs, normals, lights, textures, camera data, motion transforms, and SuperX/Cycles material settings.
- Supports sun, point, spot, and area lights with SuperX sample/softness/visibility settings.
- Supports base textures, normal maps, roughness, metallic, transparent alpha, glass/transmission, IOR, glow/emission, and approximate subsurface scattering.
- Adds a built-in edge-aware denoiser for final and preview renders.
- Adds a progressive native ABI and a CPU native renderer that can be rebuilt into `superx_native.dll`.
- Keeps CUDA as a first-class backend target. If CUDA Toolkit is unavailable, CUDA requests fall back to native CPU/Python CPU with clear status.

## Current Toolchain Note

This machine has an NVIDIA RTX GPU driver path available, but `cmake`, `cl`, and `nvcc` were not on PATH during implementation. A CPU native DLL can be built with the available MinGW `g++`; full CUDA builds still require CUDA Toolkit plus a supported compiler.

## Install in Blender

1. Open Blender 5.1 or newer.
2. Go to `Edit > Preferences > Add-ons`.
3. Use `Install...` and select `SuperX-v0.3-addon.zip`.
4. Enable `SuperX v0.3`.
5. In Render Properties, set Render Engine to `SuperX`.

## Build Native Renderer

Preferred Windows build after installing Visual Studio Build Tools, CMake, and CUDA Toolkit:

```powershell
cmake -S . -B build -DSUPERX_ENABLE_CUDA=ON
cmake --build build --config Release
```

CPU-only development build with MinGW:

```powershell
g++ -std=c++17 -DSUPERX_BUILD_DLL=1 -shared -static -static-libstdc++ -static-libgcc `
  -Inative/src -Inative/shaders `
  native/src/superx_c_api.cc native/src/superx_context.cc native/src/superx_scene.cc `
  native/src/superx_cpu_renderer.cc native/src/superx_bvh.cc `
  native/shaders/superx_bsdf.cc native/shaders/superx_lights.cc `
  -o superx_blender/superx_native.dll
```

## Project Layout

- `superx_blender/` - Blender add-on, UI, exporter, material conversion, denoiser, viewport/progressive bridge.
- `native/src/` - C ABI, scene parsing, backend abstraction, CPU renderer, BVH.
- `native/shaders/` - SuperX shader/material/light modules as `.cc` and `.hh`.
- `native/cuda/` - CUDA backend target and fallback bridge.
- `tests/` - Python, native, and Blender smoke tests.

## Limits in v0.3

CUDA kernels are represented by a real backend entry point and build path, but this environment cannot compile or validate CUDA until `nvcc` is installed. Viewport rendering is implemented as Blender render-engine viewport hooks with progressive session state; exact GPU viewport texture behavior must be verified inside Blender because `blender` is not on PATH here. Mesh deformation motion blur, volumes, hair, displacement, full Cycles node parity, and production denoising remain future work.

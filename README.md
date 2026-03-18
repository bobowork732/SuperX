# SuperX

- **Product name:** SuperX
- **Target version:** v0.2
- **Owner / author:** trd bobo

SuperX is a C++ scene editor and rendering application focused on interactive authoring, final-frame rendering, asset interchange, and delivery workflows. The repository currently contains an implementation scaffold that documents the intended product shape and provides placeholder subsystems that can be filled in coherently.

## Product overview

### Major features

- realtime viewport rendering for interactive scene editing
- final-frame path tracing for higher quality output
- scene editing with hierarchy, inspector, transform gizmos, and object creation flows
- asset import for OBJ, FBX, and glTF
- `.supxr` project serialization
- animation/timeline editing and playback
- audio/video export for review and delivery

### Current implementation status

| Area | Status | Notes |
| --- | --- | --- |
| Core app bootstrap | Scaffolded | CMake targets, feature flags, sample executable, and repository layout are in place. |
| Realtime viewport | Scaffolded | Realtime renderer interfaces and editor viewport state exist, but no graphics backend is integrated yet. |
| Path tracer | Scaffolded | Final-frame path-tracing interfaces and progressive frame status are present, without a real integrator yet. |
| Asset import/export | Scaffolded | OBJ/FBX/glTF importer and frame/video exporter placeholders exist with internal mapping structures. |
| `.supxr` format | Specified | Draft format documentation and I/O interfaces exist before serializer implementation. |
| Animation/timeline | Scaffolded | Timeline state and placeholder playback summaries are present. |
| Audio/video delivery | Scaffolded | Audio icon asset, playback/export metadata, and mux/export placeholders are documented. |

## Concise architecture overview

SuperX is organized around a few major modules:

- `renderer/` — shared render-scene contracts plus separate realtime and path-traced pipelines
- `scene/` — canonical scene graph, objects, transforms, cameras, lights, materials, and textures
- `io/` — asset import/export plus `.supxr` project persistence boundaries
- `editor/` — authoring workflows such as viewport, hierarchy, inspector, timeline, and import browser
- `animation/` — timeline and playback-oriented state
- `media/` — delivery-oriented playback/export metadata

For a more detailed description, see `docs/architecture.md`. For planned delivery milestones, see `docs/roadmap.md`.

## Project layout

- `CMakeLists.txt` — top-level build configuration and feature flags.
- `cmake/` — reserved for future helper modules and dependency bootstrap scripts.
- `docs/architecture.md` — architecture notes for rendering, scene ownership, and import/export boundaries.
- `docs/roadmap.md` — milestone breakdown for the v0.2 implementation path.
- `include/superx/` — public headers for core modules and shared types.
- `src/` — executable entry point and module implementations.
- `assets/` — runtime assets such as icons, materials, and sample content.
- `shaders/` — shader source files for viewport and path tracing pipelines.
- `third_party/` — vendored dependencies and external dependency guidance.

## Current modules

- `renderer/` — separated realtime renderer, path tracer, shared render-scene interfaces, settings, and progressive frame updates.
- `scene/` — scene graph, lights, camera, materials, and textures.
- `io/` — OBJ/FBX/glTF import, asset-to-scene mapping, `.supxr` serialization, and export pipeline hooks.
- `editor/` — editor framework shell with viewport, hierarchy, inspector, import, timeline, render-output panels, gizmos, and creation flows.
- `animation/` — timeline data and playback controls.
- `media/` — audio/video export pipeline placeholders.

## Example assets

The current scaffold expects or documents the following representative assets:

- `assets/audioicon.svg` — icon used by timeline audio playback and scrubbing controls
- `assets/models/sphere.obj` — sample OBJ mesh used to validate importer plumbing
- `assets/example_scene.fbx` — documented example FBX scene path referenced by import placeholders
- `assets/example_scene.gltf` — documented example glTF scene path referenced by import placeholders

## Integration points

The top-level build declares compile-time integration switches and provider selections for:

- windowing/input
- graphics backend(s) for the realtime viewport and GPU compute workloads
- image I/O
- denoising
- model import for OBJ, FBX, and glTF
- audio decoding/playback
- video encoding/export

See `docs/architecture.md` for the intended ownership and boundaries of these systems.

## Configure

```bash
cmake -S . -B build
```

Common feature flags:

```bash
cmake -S . -B build \
  -DSUPERX_ENABLE_WINDOWING=ON \
  -DSUPERX_ENABLE_GRAPHICS_BACKEND=ON \
  -DSUPERX_ENABLE_IMAGE_IO=ON \
  -DSUPERX_ENABLE_DENOISER=OFF \
  -DSUPERX_ENABLE_MODEL_IMPORT_OBJ=ON \
  -DSUPERX_ENABLE_MODEL_IMPORT_FBX=OFF \
  -DSUPERX_ENABLE_MODEL_IMPORT_GLTF=ON \
  -DSUPERX_ENABLE_AUDIO=OFF \
  -DSUPERX_ENABLE_VIDEO_EXPORT=OFF
```

Provider override example:

```bash
cmake -S . -B build \
  -DSUPERX_WINDOWING_PROVIDER=SDL3 \
  -DSUPERX_GRAPHICS_PROVIDER=Vulkan \
  -DSUPERX_IMAGE_IO_PROVIDER=OpenImageIO \
  -DSUPERX_DENOISER_PROVIDER=OpenImageDenoise \
  -DSUPERX_MODEL_IMPORT_PROVIDER=Assimp \
  -DSUPERX_AUDIO_PROVIDER=miniaudio \
  -DSUPERX_VIDEO_EXPORT_PROVIDER=FFmpeg
```

Additional developer options:

- `-DSUPERX_BUILD_WARNINGS=ON`
- `-DSUPERX_ENABLE_SANITIZERS=ON`

## Build

```bash
cmake --build build
```

## Run

```bash
./build/superx
```

## Dependency strategy

SuperX uses a hybrid dependency model:

- lightweight, hard-to-version assets or tiny single-header/single-library utilities may be vendored under `third_party/`
- heavyweight SDKs and platform-specific toolchains should remain externally installed and be bound through CMake cache variables or future finder/bootstrap modules
- optional integrations must be disableable with the `SUPERX_ENABLE_*` flags so the core project still configures cleanly on machines without every SDK installed

See `third_party/README.md` for the current vendor/bootstrap policy.

## Editor workflow scaffold

The current editor scaffold includes:

- a realtime viewport panel with a default `640x360` preview surface
- scene hierarchy and inspector/properties panels
- a file explorer/import panel
- a timeline panel with start/end frame state and playback
- a render settings/output panel
- move/rotate/scale transform gizmo support metadata
- object creation actions for mesh, camera, and light types
- progressive render-preview status text for in-editor convergence feedback
- an `assets/audioicon.svg` UI asset wired to playback/scrubbing controls

## Rendering subsystem scaffold

The renderer scaffold now separates:

- a realtime renderer for interactive viewport feedback
- a path tracer for final-frame progressive sampling
- shared camera/mesh/material/texture/light data contracts used by both renderers
- render settings covering output resolution, viewport resolution, sample count, denoise, motion blur, and CPU/GPU backend selection
- a built-in sample scene for validating light transport, material assignments, textures, and camera controls

## Asset I/O scaffold

The current asset I/O layer includes:

- `src/io/import/` scaffolded importers for OBJ, FBX, and glTF
- imported-asset mapping into internal scene objects, materials, textures, lights, cameras, animation tracks, bones, and shape keys
- `src/io/export/` scaffolded frame-sequence and MP4/audio-mux export paths
- file-explorer integration metadata for interactively importing supported asset types into the current scene
- a sample OBJ asset at `assets/models/sphere.obj` for test handling coverage

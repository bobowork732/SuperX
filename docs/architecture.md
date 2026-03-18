# SuperX Architecture

## Concise module overview

- `renderer/` owns realtime and final-frame rendering pipelines plus shared render-scene contracts.
- `scene/` owns canonical editable scene data used across the application.
- `io/` owns import/export and `.supxr` persistence boundaries.
- `editor/` owns interactive authoring workflows and panel composition.
- `animation/` owns playback/timeline-oriented state.
- `media/` owns review/delivery-oriented playback and export metadata.

## Rendering backends

SuperX currently targets a split rendering model:

- **Realtime viewport:** intended to use a modern graphics API such as Vulkan by default, with room for backend substitutions later if platform needs require it.
- **Path tracer / GPU compute:** expected to share the same low-level device abstraction where practical, while keeping its scheduling, accumulation, and denoising pipeline logically separate from the editor viewport.

The top-level CMake configuration exposes provider variables for these integration points so the repository can document the intended stack before concrete SDK binding code is added. The renderer scaffold itself is split into a realtime viewport renderer, a final-frame path tracer, and shared render-scene abstractions so both pipelines consume the same camera/material/light contracts.

## Path tracer vs realtime viewport responsibilities

### Realtime viewport

The realtime viewport is responsible for:

- responsive camera navigation and editor overlays
- selection/highlight rendering
- fast material and lighting previews
- presenting scene edits with low latency

### Path tracer

The path tracer is responsible for:

- physically based lighting evaluation
- progressive sampling and accumulation
- offline-quality output preparation
- denoiser handoff and final-frame export inputs

These subsystems should share scene data contracts, but they should remain independently swappable so editor interactivity does not force path-tracing implementation details into the viewport renderer.

## Scene and file-format boundaries

The `scene/` module owns the editor-facing scene graph and canonical runtime state:

- nodes and hierarchy
- camera definitions
- lights
- materials
- textures and image references
- animation bindings and timeline-relevant state

The `.supxr` format should serialize this canonical editor scene state and project metadata. External formats such as OBJ, FBX, and glTF should be translated into the scene model through importer adapters rather than leaking format-specific concepts throughout the editor.

## Importer/exporter boundaries

The `io/` module should define format-agnostic interfaces and route work to specialized adapters:

- **OBJ importer:** geometry-focused mesh ingest with material lookup support
- **FBX importer:** richer scene ingest for transforms, animation, and interchange data
- **glTF importer:** modern asset/package ingest for geometry, materials, textures, and animation
- **`.supxr` serializer:** project-native save/load path for editor sessions
- **media export adapters:** still images, image sequences, encoded video, and optional audio muxing

This boundary lets the rest of the application depend on stable scene contracts while individual import/export implementations can vary by SDK or vendor availability.

## Dependency and vendor strategy

SuperX distinguishes between dependencies that should be checked in and dependencies that should remain external:

### Candidates to vendor in `third_party/`

- small header-only helpers
- tiny permissively licensed utilities
- local patches or wrapper layers authored specifically for SuperX

### Candidates to keep external

- windowing libraries
- graphics SDKs and shader toolchains
- image I/O suites
- denoisers
- model import SDKs
- audio and video codec stacks

Where possible, external integrations should be represented by compile-time feature flags and provider strings so developers can build a reduced-capability editor shell even without the full production dependency set installed.


## Editor framework boundaries

The `editor/` module owns panel composition and authoring workflows, including:

- realtime viewport presentation and progressive render feedback
- scene hierarchy selection and inspector editing
- import browsing and file-explorer style ingest entry points
- timeline playback with start/end range editing and audio scrubbing UI
- render settings/output configuration
- transform gizmos and object creation flows for meshes, cameras, and lights

The editor should orchestrate these workflows without owning the canonical scene, renderer, or media-export data models directly.


## Asset I/O boundaries

The `io/` layer should translate imported OBJ, FBX, and glTF content into canonical scene objects consumed by both the editor and renderer. Import mappings must preserve source cameras, lights, animation tracks, bones, shape keys, and material/texture assignments whenever the source format provides them. Export adapters under `io/export/` should handle frame sequences, MP4 assembly, and optional audio muxing without leaking container-specific details into scene editing code.

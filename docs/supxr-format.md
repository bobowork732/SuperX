# `.supxr` Format Specification

## Status

- **Format name:** SuperX Scene Exchange / Project Format (`.supxr`)
- **Status:** draft v0
- **Primary goal:** preserve the full editable SuperX project state without lossy omission of imported scene, animation, rigging, material, or timeline data

## Container decision

`.supxr` is defined as a **hybrid** format.

- **Text portion:** UTF-8 JSON documents for metadata, manifests, object graphs, animation descriptors, and user-editable project settings.
- **Binary portion:** optional chunked payloads for large mesh streams, baked caches, waveform previews, thumbnails, and future dense animation data.

### Why hybrid instead of pure text or pure binary?

- text metadata makes diffs, debugging, and version migration easier
- binary payload sections avoid bloating the main document with large geometry or cache blobs
- imported asset provenance can be tracked clearly in text while still allowing efficient packed project snapshots

## Top-level layout

A `.supxr` package must contain or logically expose the following top-level sections.

### 1. `scene_metadata`

Required fields:

- format version
- project name
- authoring application/version
- creation and last-saved timestamps
- scene units and axis conventions
- source import manifest for FBX, glTF, OBJ, textures, and audio
- content hashes or UUIDs for stable cross-section references

### 2. `objects`

Defines scene objects and transforms.

Required capabilities:

- stable object IDs
- object type classification
- parent/child hierarchy
- local transform (translation, rotation, scale)
- optional world transform cache
- visibility/selectability/editor state
- references to mesh, light, camera, skeleton, or audio entities

### 3. `mesh_references`

Describes mesh ownership and bindings.

Required capabilities:

- internal mesh IDs
- links to imported source meshes and sub-meshes
- material-slot assignments per primitive/sub-mesh
- instancing support
- optional binary payload references for packed geometry/cache data

### 4. `materials_and_textures`

Defines materials, textures, and assignments.

Required capabilities:

- material IDs and names
- shader model classification
- numeric parameter values
- texture bindings and sampler state
- mapping to mesh primitives/object slots
- preservation of imported material assignments from FBX/glTF/OBJ pipelines

### 5. `lights`

Must support the following light types:

- sun
- point
- spot
- area

Required capabilities:

- shared light IDs
- color, intensity, temperature/exposure fields
- shape/size data where applicable
- shadow and visibility controls
- animation-ready channel references

### 6. `cameras`

Required capabilities:

- camera IDs and names
- perspective/orthographic mode
- field of view or orthographic size
- near/far planes
- sensor/output framing metadata
- depth of field parameters
- object binding to scene transforms

### 7. `animation_clips`

Required capabilities:

- clip IDs and names
- source import provenance
- clip frame ranges and timing scale
- channel grouping by object/material/light/camera/rig target
- non-destructive remapping from imported FBX/glTF animation tracks

### 8. `bones_and_rigging`

Required capabilities:

- skeleton IDs and bone hierarchy
- bind pose/rest pose data
- skin cluster or weight references
- mapping between objects, meshes, and skeletons
- preservation of imported rig structure without flattening away hierarchy details

### 9. `shape_keys`

Required capabilities:

- morph target IDs and names
- per-target default weights
- target-to-mesh associations
- animation channel references for keyframed shape-key weights
- preservation of imported blend-shape/morph-target data

### 10. `timeline`

Required capabilities:

- global frame rate/time base
- playback start/end/work ranges
- markers and editorial ranges
- interpolation defaults and per-channel overrides
- clip layering or track assignment metadata

### 11. `audio_tracks`

Required capabilities:

- audio clip IDs and source references
- decode/playback metadata
- timeline offsets and trim ranges
- gain/pan/mute/solo state
- sync linkage for preview and final export

### 12. `render_settings`

Required capabilities:

- output resolution
- render samples or quality tier
- denoise enabled/provider/settings
- motion blur enabled/settings
- renderer choice (realtime preview vs path-traced output)
- output pass/export preset references

## Preservation requirements

`.supxr` must preserve imported FBX/glTF/OBJ scene data without lossy omission of:

- node hierarchy and transforms
- mesh-to-object bindings and instances
- material assignments and texture bindings
- lights and cameras
- animation clips and timing
- skeletons, skinning, and bone relationships
- shape keys / morph targets
- source provenance needed for reimport workflows

If SuperX cannot represent a source-specific concept natively, the format should store it in extension metadata rather than silently dropping it.

## Versioning and extensions

- every file must declare a format version in `scene_metadata`
- optional extensions should use namespaced keys to avoid collisions
- unknown extensions must be preserved on round-trip save whenever possible

## Suggested logical package contents

A future on-disk package may contain entries similar to:

- `manifest.json`
- `scene/objects.json`
- `scene/materials.json`
- `scene/animation.json`
- `scene/audio.json`
- `payloads/meshes.bin`
- `payloads/cache.bin`
- `thumbnails/preview.png`

The exact physical layout can evolve as long as the required logical sections above remain representable.

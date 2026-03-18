# SuperX Roadmap

## Target

- **Product:** SuperX
- **Target version:** v0.2
- **Owner / author:** trd bobo

## Milestones

### 1. Core app bootstrap

Goal: establish the repository, build system, dependency strategy, and baseline executable.

Current status: scaffolded.

Planned work:

- stabilize the public module boundaries
- finalize dependency bootstrap helpers
- add automated tests and CI validation

### 2. Realtime viewport

Goal: provide interactive scene editing and camera navigation.

Current status: scaffolded.

Planned work:

- integrate an actual graphics backend
- draw scene geometry, lights, and overlays
- connect selection and gizmo interaction to scene editing

### 3. Path tracer

Goal: produce higher quality progressive renders for final-frame output.

Current status: scaffolded.

Planned work:

- implement sampling/integration
- connect denoise and motion-blur settings
- share scene/material/light state with the viewport pipeline

### 4. Asset import

Goal: ingest OBJ, FBX, and glTF content into the canonical SuperX scene model.

Current status: scaffolded.

Planned work:

- bind real importer SDKs
- preserve materials, textures, cameras, lights, animation, bones, and shape keys
- support interactive import via the file explorer panel

### 5. `.supxr` format

Goal: serialize editable project state and re-open it reliably.

Current status: specified.

Planned work:

- implement load/save paths from the draft spec
- add migration/versioning tests
- preserve extension metadata and source provenance on round-trip

### 6. Animation / timeline

Goal: support playback, scrubbing, and timeline editing for animated scenes.

Current status: scaffolded.

Planned work:

- add editable tracks and clip management
- connect scene channels to the timeline UI
- support imported animation retiming and work ranges

### 7. Audio / video export

Goal: deliver rendered output as reviewable media.

Current status: scaffolded.

Planned work:

- export frame sequences and MP4 output
- add optional audio embedding/muxing
- support render queue presets and delivery profiles

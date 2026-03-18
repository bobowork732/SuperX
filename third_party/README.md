# Third-party dependencies

## Vendor policy

Use `third_party/` for source that must be checked in with the repository, such as:

- small header-only libraries
- tiny permissively licensed helper libraries
- SuperX-owned adapter layers or patches that wrap external SDKs

Avoid checking in heavyweight vendor SDKs unless there is a compelling licensing and maintenance reason to do so.

## External dependency policy

The following subsystem families are expected to be externally installed or fetched by future bootstrap tooling instead of being committed directly:

- windowing/input libraries
- graphics backend SDKs and shader tools
- image I/O libraries
- denoisers
- model import SDKs for OBJ, FBX, and glTF pipelines
- audio decode/playback stacks
- video encoding/export stacks

## Bootstrap strategy

Near-term bootstrap is intentionally documentation-first:

1. select providers through the top-level CMake cache variables
2. enable only the integrations available on the current machine with `SUPERX_ENABLE_*` flags
3. add future finder/bootstrap modules under `cmake/` once concrete providers are locked in

This keeps the scaffold portable while making the eventual source-vs-external dependency split explicit.

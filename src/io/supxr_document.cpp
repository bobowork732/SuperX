#include "superx/io/supxr_document.hpp"

namespace superx::io {

std::string SupxrDocumentIO::storageModel() const {
    return "Hybrid .supxr container: UTF-8 JSON metadata/manifests plus optional binary payload blocks for large animation, mesh, and media data.";
}

std::vector<SupxrSection> SupxrDocumentIO::requiredSections() const {
    return {
        {"scene_metadata", "Project identity, versioning, source imports, units, and coordinate conventions."},
        {"objects", "Scene objects, hierarchy, transforms, parenting, and stable object identifiers."},
        {"mesh_references", "Mesh assets, primitive bindings, external source links, and per-object mesh assignments."},
        {"materials_and_textures", "Material graphs, texture bindings, sampler settings, and material assignments."},
        {"lights", "Sun, point, spot, and area light definitions with animation-ready properties."},
        {"cameras", "Camera transforms, projection settings, and active camera metadata."},
        {"animation_clips", "Named clips, channels, retiming metadata, and imported animation mappings."},
        {"bones_and_rigging", "Skeleton hierarchies, bind poses, skin weights, and rig references."},
        {"shape_keys", "Morph target definitions, per-target weights, and animation channels."},
        {"timeline", "Playback ranges, markers, frame rate, and interpolation defaults/overrides."},
        {"audio_tracks", "Editorial audio clips, offsets, gain, and routing metadata."},
        {"render_settings", "Resolution, samples, denoise, motion blur, output passes, and export presets."},
    };
}

SupxrFeatureSupport SupxrDocumentIO::preservationGuarantees() const {
    return SupxrFeatureSupport {};
}

std::string SupxrDocumentIO::loadInterfaceSummary() const {
    return "Load .supxr by reconstructing canonical scene state plus imported source provenance for FBX/glTF/OBJ assets without dropping animation or material bindings.";
}

std::string SupxrDocumentIO::saveInterfaceSummary() const {
    return "Save .supxr by serializing canonical scene data, timeline state, rigging, shape keys, render settings, and source import mappings into a hybrid container.";
}

} // namespace superx::io

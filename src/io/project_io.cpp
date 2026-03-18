#include "superx/io/project_io.hpp"

#include "superx/io/export/frame_exporter.hpp"
#include "superx/io/export/video_exporter.hpp"
#include "superx/io/import/fbx_importer.hpp"
#include "superx/io/import/gltf_importer.hpp"
#include "superx/io/import/obj_importer.hpp"

namespace superx::io {

std::vector<ImportCapability> ProjectIO::supportedImports() const {
    return {
        {AssetFormat::Obj, "OBJ mesh import placeholder"},
        {AssetFormat::Fbx, "FBX scene import placeholder"},
        {AssetFormat::Gltf, "glTF asset import placeholder"},
    };
}

std::string ProjectIO::serializationFormat() const {
    return "SuperX serialization placeholder: .supxr scene documents with import/export metadata.";
}

std::string ProjectIO::exportCapabilities() const {
    return "Export placeholder: image sequences, rendered frames, MP4 assembly, and optional audio muxing output.";
}

SupxrDocumentIO ProjectIO::supxrInterface() const {
    return SupxrDocumentIO {};
}

std::vector<importing::ImportResult> ProjectIO::exampleImports() const {
    const importing::ObjImporter objImporter;
    const importing::FbxImporter fbxImporter;
    const importing::GltfImporter gltfImporter;

    return {
        objImporter.importAsset("assets/models/sphere.obj"),
        fbxImporter.importAsset("assets/example_scene.fbx"),
        gltfImporter.importAsset("assets/example_scene.gltf"),
    };
}

std::vector<exporting::ExportRequest> ProjectIO::exampleExports() const {
    return {
        {exporting::ExportKind::ImageSequence, {1920, 1080}, false, "renders/sequence/"},
        {exporting::ExportKind::Mp4Video, {1920, 1080}, false, "renders/review.mp4"},
        {exporting::ExportKind::AudioMuxedVideo, {1920, 1080}, true, "renders/final_with_audio.mp4"},
    };
}

FileExplorerImportAction ProjectIO::fileExplorerIntegration() const {
    return FileExplorerImportAction {
        .panelName = "Import Browser",
        .interactionSummary = "The file explorer can add OBJ, FBX, and glTF assets directly into the current scene and create mapped scene objects for editor and renderer use.",
        .acceptedExtensions = {".obj", ".fbx", ".gltf", ".glb"},
    };
}

} // namespace superx::io

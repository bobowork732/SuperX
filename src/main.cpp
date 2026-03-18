#include "superx/animation/timeline.hpp"
#include "superx/editor/editor_app.hpp"
#include "superx/io/project_io.hpp"
#include "superx/media/export_pipeline.hpp"
#include "superx/renderer/renderer_system.hpp"
#include "superx/scene/scene.hpp"

#include <iostream>

int main() {
    const superx::renderer::RendererSystem renderer;
    const superx::scene::Scene scene;
    const superx::io::ProjectIO projectIo;
    const superx::editor::EditorApp editor;
    const superx::animation::Timeline timeline;
    const superx::media::ExportPipeline exportPipeline;
    const auto framework = editor.defaultFramework();

    std::cout << editor.name() << '\n';
    std::cout << renderer.describePathTracer() << '\n';
    const auto preview = renderer.interactivePreviewFrame();
    const auto finalFrame = renderer.finalFramePreview(16);

    std::cout << renderer.describeRealtimeViewport() << '\n';
    std::cout << renderer.sampleSceneSummary() << '\n';
    std::cout << "Viewport progressive update: " << preview.status << " (" << preview.resolution.width << "x" << preview.resolution.height << ")\n";
    std::cout << "Final-frame progress: " << finalFrame.status << " completion=" << finalFrame.completion << '\n';
    std::cout << scene.summary() << '\n';
    std::cout << scene.creationFlowSummary() << '\n';
    std::cout << projectIo.serializationFormat() << '\n';
    const auto imports = projectIo.exampleImports();
    const auto exports = projectIo.exampleExports();
    const auto fileExplorer = projectIo.fileExplorerIntegration();

    std::cout << projectIo.supxrInterface().storageModel() << '\n';
    std::cout << editor.availablePanels() << '\n';
    std::cout << editor.gizmoSupportSummary() << '\n';
    std::cout << editor.objectCreationSummary() << '\n';
    std::cout << editor.renderProgressSummary() << '\n';
    std::cout << editor.audioControlsSummary() << '\n';
    std::cout << editor.fileExplorerImportSummary() << '\n';
    std::cout << "Viewport default: " << framework.viewport.resolution.width << "x" << framework.viewport.resolution.height << " - " << framework.viewport.statusText << '\n';
    std::cout << timeline.describePlayback() << '\n';
    std::cout << exportPipeline.describeVideoExport() << '\n';
    std::cout << "Playback controls icon: " << exportPipeline.playbackControls().audioIconAsset << '\n';
    std::cout << "Example imports: " << imports.at(0).summary << " | " << imports.at(1).summary << " | " << imports.at(2).summary << '\n';
    std::cout << "Mapped animation/bones/shape-keys from FBX: " << imports.at(1).mapping.animationTracks.size() << "/" << imports.at(1).mapping.bones.size() << "/" << imports.at(1).mapping.shapeKeys.size() << '\n';
    std::cout << "File explorer: " << fileExplorer.interactionSummary << '\n';
    std::cout << "Export targets: " << exports.at(0).destination << ", " << exports.at(1).destination << ", " << exports.at(2).destination << '\n';

    return 0;
}

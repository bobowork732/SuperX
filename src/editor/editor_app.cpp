#include "superx/editor/editor_app.hpp"

namespace superx::editor {

std::string EditorApp::name() const {
    return "SuperX Editor";
}

std::string EditorApp::viewportMode() const {
    return "Realtime viewport panel scaffolded at a default 640x360 editor preview with progressive render updates.";
}

std::string EditorApp::availablePanels() const {
    return "Panels: realtime viewport, scene hierarchy, inspector/properties, file explorer/import, timeline, and render settings/output.";
}

EditorFramework EditorApp::defaultFramework() const {
    return EditorFramework {
        .viewport = {{640, 360}, true, 0.35F, "Preview rendering 35% complete"},
        .timeline = {0, 240, 48, true, true, "assets/audioicon.svg"},
        .inspector = {"Root", GizmoMode::Move},
        .fileExplorer = {{".obj", ".fbx", ".gltf", ".glb"}, "Drop assets here to import into the current scene", true},
        .panels = {
            {PanelKind::RealtimeViewport, "Viewport", true},
            {PanelKind::SceneHierarchy, "Scene Hierarchy", true},
            {PanelKind::Inspector, "Inspector", true},
            {PanelKind::FileExplorer, "Import Browser", true},
            {PanelKind::Timeline, "Timeline", true},
            {PanelKind::RenderOutput, "Render Output", true},
        },
        .creationActions = {
            {CreationKind::Mesh, "Create Mesh"},
            {CreationKind::Camera, "Create Camera"},
            {CreationKind::Light, "Create Light"},
        },
    };
}

std::string EditorApp::gizmoSupportSummary() const {
    return "Transform gizmos support move, rotate, and scale manipulation on the current object selection.";
}

std::string EditorApp::objectCreationSummary() const {
    return "Object creation flows are scaffolded for mesh, camera, and light types from the editor toolbar and hierarchy context menu.";
}

std::string EditorApp::renderProgressSummary() const {
    return "Render-progress UI supports progressive viewport refresh so preview imagery updates while path-traced rendering converges.";
}

std::string EditorApp::audioControlsSummary() const {
    return "Timeline playback includes start/end frame controls, playback state, audio scrubbing, and an audio icon wired from assets/audioicon.svg.";
}

std::string EditorApp::fileExplorerImportSummary() const {
    return "File explorer integration supports dropping OBJ, FBX, glTF, and GLB assets into the current scene and routing them through import mapping.";
}

} // namespace superx::editor

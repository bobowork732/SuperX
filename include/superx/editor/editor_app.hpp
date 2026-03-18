#pragma once

#include "superx/core/types.hpp"

#include <string>
#include <vector>

namespace superx::editor {

enum class PanelKind {
    RealtimeViewport,
    SceneHierarchy,
    Inspector,
    FileExplorer,
    Timeline,
    RenderOutput
};

enum class GizmoMode {
    Move,
    Rotate,
    Scale
};

enum class CreationKind {
    Mesh,
    Camera,
    Light
};

struct PanelDescriptor {
    PanelKind kind {PanelKind::RealtimeViewport};
    std::string title;
    bool visible {true};
};

struct ViewportState {
    Resolution resolution {640, 360};
    bool progressivePreviewEnabled {true};
    float renderProgress {0.0F};
    std::string statusText;
};

struct TimelinePanelState {
    int startFrame {0};
    int endFrame {240};
    int currentFrame {0};
    bool playing {false};
    bool audioScrubbingEnabled {true};
    std::string audioIconAsset;
};

struct InspectorState {
    Identifier selectedObjectId {"Root"};
    GizmoMode activeGizmo {GizmoMode::Move};
};

struct CreationAction {
    CreationKind kind {CreationKind::Mesh};
    std::string label;
};

struct FileExplorerState {
    std::vector<std::string> acceptedExtensions;
    std::string dropTargetLabel;
    bool importIntoCurrentScene {true};
};

struct EditorFramework {
    ViewportState viewport;
    TimelinePanelState timeline;
    InspectorState inspector;
    FileExplorerState fileExplorer;
    std::vector<PanelDescriptor> panels;
    std::vector<CreationAction> creationActions;
};

class EditorApp {
public:
    [[nodiscard]] std::string name() const;
    [[nodiscard]] std::string viewportMode() const;
    [[nodiscard]] std::string availablePanels() const;
    [[nodiscard]] EditorFramework defaultFramework() const;
    [[nodiscard]] std::string gizmoSupportSummary() const;
    [[nodiscard]] std::string objectCreationSummary() const;
    [[nodiscard]] std::string renderProgressSummary() const;
    [[nodiscard]] std::string audioControlsSummary() const;
    [[nodiscard]] std::string fileExplorerImportSummary() const;
};

} // namespace superx::editor

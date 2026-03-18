#include "superx/io/export/frame_exporter.hpp"

namespace superx::io::exporting {

std::string FrameExporter::name() const {
    return "Frame Exporter";
}

std::string FrameExporter::exportAsset(const ExportRequest& request) const {
    return "Frame sequence export placeholder: write rendered frames to '" + request.destination + "' at " + std::to_string(request.resolution.width) + "x" + std::to_string(request.resolution.height) + ".";
}

} // namespace superx::io::exporting

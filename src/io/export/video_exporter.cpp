#include "superx/io/export/video_exporter.hpp"

namespace superx::io::exporting {

std::string VideoExporter::name() const {
    return "Video Exporter";
}

std::string VideoExporter::exportAsset(const ExportRequest& request) const {
    const std::string mode = request.includeAudio ? "MP4 assembly with audio muxing" : "MP4 assembly without audio";
    return "Video export placeholder: " + mode + " to '" + request.destination + "'.";
}

} // namespace superx::io::exporting

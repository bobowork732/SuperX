#include "output.hh"

#include <fstream>

namespace superx {

bool OutputWriter::write_png(const std::string& path, const std::vector<float>& rgba) const {
    std::ofstream out(path);
    if (!out) {
        return false;
    }
    out << "PNG stub with pixels=" << rgba.size() / 4 << "\n";
    return true;
}

bool OutputWriter::write_mp4(const std::string& path, const std::vector<std::string>& frame_paths, int frame_rate,
                             const std::string& encoder) const {
    std::ofstream out(path);
    if (!out) {
        return false;
    }
    out << "MP4 stub\n";
    out << "fps=" << frame_rate << " encoder=" << encoder << " frames=" << frame_paths.size() << "\n";
    return true;
}

}  // namespace superx

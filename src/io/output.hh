#pragma once

#include <string>
#include <vector>

namespace superx {

class OutputWriter {
public:
    bool write_png(const std::string& path, const std::vector<float>& rgba) const;
    bool write_mp4(const std::string& path, const std::vector<std::string>& frame_paths, int frame_rate,
                   const std::string& encoder) const;
};

}  // namespace superx

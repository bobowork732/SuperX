#pragma once

#include "superx/io/export/asset_export.hpp"

namespace superx::io::exporting {

class FrameExporter final : public AssetExporter {
public:
    [[nodiscard]] std::string name() const override;
    [[nodiscard]] std::string exportAsset(const ExportRequest& request) const override;
};

} // namespace superx::io::exporting

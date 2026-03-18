#pragma once

#include "superx/io/import/asset_import.hpp"

namespace superx::io::importing {

class ObjImporter final : public AssetImporter {
public:
    [[nodiscard]] std::string name() const override;
    [[nodiscard]] ImportResult importAsset(const std::string& path) const override;
};

} // namespace superx::io::importing

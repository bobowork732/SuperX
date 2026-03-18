#pragma once

#include "superx/core/types.hpp"
#include "superx/io/supxr_document.hpp"
#include "superx/io/export/asset_export.hpp"
#include "superx/io/import/asset_import.hpp"

#include <string>
#include <vector>

namespace superx::io {

struct ImportCapability {
    AssetFormat format {AssetFormat::Unknown};
    std::string description;
};

struct FileExplorerImportAction {
    std::string panelName;
    std::string interactionSummary;
    std::vector<std::string> acceptedExtensions;
};

class ProjectIO {
public:
    [[nodiscard]] std::vector<ImportCapability> supportedImports() const;
    [[nodiscard]] std::string serializationFormat() const;
    [[nodiscard]] std::string exportCapabilities() const;
    [[nodiscard]] SupxrDocumentIO supxrInterface() const;
    [[nodiscard]] std::vector<importing::ImportResult> exampleImports() const;
    [[nodiscard]] std::vector<exporting::ExportRequest> exampleExports() const;
    [[nodiscard]] FileExplorerImportAction fileExplorerIntegration() const;
};

} // namespace superx::io

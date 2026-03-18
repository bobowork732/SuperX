#pragma once

#include <string>
#include <vector>

namespace superx::io {

struct SupxrSection {
    std::string name;
    std::string purpose;
};

struct SupxrFeatureSupport {
    bool preservesNodeHierarchy {true};
    bool preservesMaterialAssignments {true};
    bool preservesAnimationClips {true};
    bool preservesRigging {true};
    bool preservesShapeKeys {true};
    bool preservesImportedSourceReferences {true};
};

class SupxrDocumentIO {
public:
    [[nodiscard]] std::string storageModel() const;
    [[nodiscard]] std::vector<SupxrSection> requiredSections() const;
    [[nodiscard]] SupxrFeatureSupport preservationGuarantees() const;
    [[nodiscard]] std::string loadInterfaceSummary() const;
    [[nodiscard]] std::string saveInterfaceSummary() const;
};

} // namespace superx::io

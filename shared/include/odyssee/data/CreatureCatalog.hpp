#pragma once

#include "odyssee/data/Catalog.hpp"
#include "odyssee/data/CreatureDef.hpp"
#include "odyssee/data/DataError.hpp"

#include <optional>
#include <span>
#include <string>
#include <string_view>
#include <vector>

namespace odyssee::data {

struct CreatureCatalogResult;

/// Tous les animaux (data/creatures.txt), vérifiés contre le catalogue d'objets.
class CreatureCatalog {
  public:
    /// Charge depuis du texte en mémoire (nom « creatures.txt » dans les erreurs).
    [[nodiscard]] static CreatureCatalogResult fromText(std::string_view text,
                                                        const Catalog& items);
    /// Charge creatures.txt dans le dossier `dataDir`.
    [[nodiscard]] static CreatureCatalogResult fromDirectory(const std::string& dataDir,
                                                             const Catalog& items);

    [[nodiscard]] std::span<const CreatureDef> creatures() const { return _creatures; }
    /// L'animal d'identifiant texte `key` (nullptr si inconnu).
    [[nodiscard]] const CreatureDef* find(std::string_view key) const;

  private:
    static CreatureCatalogResult build(std::string_view text, std::string_view file,
                                       const Catalog& items);

    std::vector<CreatureDef> _creatures;
};

struct CreatureCatalogResult {
    std::optional<CreatureCatalog> catalog; ///< vide en cas d'erreur
    std::optional<DataError> error;
};

} // namespace odyssee::data

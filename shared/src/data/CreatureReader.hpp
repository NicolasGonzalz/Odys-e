#pragma once

// Lecture interne de data/creatures.txt : blocs « [creature …] » → CreatureDef, avec vérification des
// objets cités (catalogue d'objets chargé avant).

#include "odyssee/data/Catalog.hpp"
#include "odyssee/data/CreatureDef.hpp"
#include "odyssee/data/DataError.hpp"
#include "odyssee/data/DataText.hpp"

#include <optional>
#include <string_view>
#include <vector>

namespace odyssee::data {

struct CreaturesRead {
    std::vector<CreatureDef> creatures; ///< indice = CreatureDef::rank
    std::optional<DataError> error;
};

[[nodiscard]] CreaturesRead readCreatures(const std::vector<DataBlock>& blocks,
                                          const Catalog& items, std::string_view file);

} // namespace odyssee::data

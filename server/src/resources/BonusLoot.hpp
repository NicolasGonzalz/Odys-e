#pragma once

#include "resources/Harvesting.hpp"
#include "resources/SeededRandom.hpp"

#include "odyssee/data/ResourceDef.hpp"

#include <vector>

namespace odyssee::server {

/// Tire le butin en plus d'une ressource qui vient d'être vidée (lignes « bonus » de
/// data/resources.txt) : chaque bonus a sa chance, sans dépendre des autres. Même générateur,
/// mêmes tirages.
[[nodiscard]] std::vector<Harvest> rollBonuses(const data::ResourceDef& type,
                                               SeededRandom& random);

} // namespace odyssee::server

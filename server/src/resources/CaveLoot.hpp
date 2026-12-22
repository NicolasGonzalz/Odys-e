#pragma once

#include "ResourceScatter.hpp"
#include "odyssee/data/ResourceCatalog.hpp"
#include "odyssee/world/WorldFile.hpp"

#include <span>
#include <vector>

namespace odyssee::server {

/// Loot des grottes : le fichier monde porte des marqueurs Loot (tools/worldgen/export_world.py)
/// nommés « <grotte>/caisse » ou « <grotte>/filon_N ». Une caisse de survivant au fond de
/// chaque salle (ravitaillement ou matériel, en alternance d'une grotte à l'autre), des filons
/// de minerai contre les parois. Les types absents de data/resources.txt sont ignorés.
[[nodiscard]] std::vector<PlacedResource> caveLoot(std::span<const world::Marker> markers,
                                                   const data::ResourceCatalog& types);

} // namespace odyssee::server

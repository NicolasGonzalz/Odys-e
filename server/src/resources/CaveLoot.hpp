#pragma once

#include "ResourceScatter.hpp"
#include "odyssee/data/ResourceCatalog.hpp"
#include "odyssee/world/WorldFile.hpp"

#include <span>
#include <vector>

namespace odyssee::server {

/// Loot des grottes et des boutiques : le fichier monde porte des marqueurs Loot (tools/worldgen/export_world.py)
/// nommés « <grotte>/caisse_vivres… », « <grotte>/caisse_tech… » ou « <grotte>/filon… » : caisses
/// de survivant (ravitaillement ou matériel) et filons de minerai. Les grottes ont une caisse et
/// deux filons, les bunkers trois caisses. Les boutiques
/// de la ville ont leurs meubles : armoires, rayons, frigos, casiers (« loot » dans
/// tools/worldgen/elements.json). Les types absents de data/resources.txt sont ignorés.
[[nodiscard]] std::vector<PlacedResource> caveLoot(std::span<const world::Marker> markers,
                                                   const data::ResourceCatalog& types);

} // namespace odyssee::server

#pragma once

#include "Inventory.hpp"
#include "Vitals.hpp"

#include "odyssee/data/Catalog.hpp"

#include <cstddef>

namespace odyssee::server {

/// L'objet de la case `slot` (barre d'outils), s'il y en a un et que c'est un outil : ce que le
/// joueur tient pour récolter. Sinon, mains nues.
[[nodiscard]] std::optional<data::ItemId> heldToolOf(const Inventory& inventory, std::size_t slot,
                                                     const data::Catalog& catalog);

/// Utilise l'objet de la case `slot` (touche E) : un consommable est mangé ou bu (faim et soif
/// remontent de `eat` et `drink` points de %), et un exemplaire disparaît, ou laisse son récipient
/// vide (`leaves`). Cru ou sale, il coûte `hurt` points de vie, sans tuer. Faux si rien à faire.
bool useItem(Inventory& inventory, std::size_t slot, Vitals& vitals, const data::Catalog& catalog);

/// Remplit d'eau le récipient de la case `slot` (`fill`). Faux si ce n'en est pas un.
bool fillContainer(Inventory& inventory, std::size_t slot, const data::Catalog& catalog);

/// Une gorgée bue à même la rivière : un peu de soif en moins, et un peu malade.
void sipWater(Vitals& vitals);

} // namespace odyssee::server

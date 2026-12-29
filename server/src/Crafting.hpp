#pragma once

#include "Inventory.hpp"

#include "odyssee/data/Catalog.hpp"
#include "odyssee/net/GameEvents.hpp"

#include <cstdint>
#include <functional>
#include <optional>

namespace odyssee::server {

/// Composant : la fabrication en cours d'un joueur (T047), une seule à la fois.
struct Crafting {
    std::uint16_t recipe = 0;    ///< rang de la recette dans data/recipes.txt
    std::uint32_t ticksLeft = 0; ///< 0 : rien en cours
};

/// Commence une fabrication : vérifie la recette, le poste et les ingrédients, puis retire les
/// ingrédients (ils sont « dans l'établi » pendant la fabrication). Le résultat dit au joueur
/// ce qui se passe ; seul Started a changé quelque chose.
///
/// `isNear` dit si le joueur est à côté d'un poste (toujours vrai pour « à la main ») ; il ne
/// compte qu'au début : on peut s'éloigner pendant la fabrication. `isReady` : le groupe peut-il franchir
/// cette étape de la trame (recettes « milestone ») ?
[[nodiscard]] net::CraftOutcome startCraft(Crafting& crafting, Inventory& inventory,
                                           std::uint16_t recipe, const data::Catalog& catalog,
                                           const std::function<bool(data::Station)>& isNear,
                                           const std::function<bool(quest::Milestone)>& isReady);

/// Une fabrication qui vient de finir : sa recette, et ce qui n'a pas tenu dans l'inventaire.
struct CraftDone {
    std::uint16_t recipe = 0;
    data::ItemStack spare{{}, 0};
};

/// Un tick de fabrication. Quand elle finit, le résultat est mis dans l'inventaire, sauf une étape de la trame.
[[nodiscard]] std::optional<CraftDone> stepCraft(Crafting& crafting, Inventory& inventory,
                                                     const data::Catalog& catalog);

} // namespace odyssee::server

#pragma once

#include "odyssee/data/RecipeDef.hpp"

#include <cstddef>
#include <cstdint>
#include <optional>
#include <string_view>

namespace odyssee::data {

/// Sorte de poste posé dans le monde : les drapeaux de son entité réseau. Valeurs figées
/// (réseau et sauvegardes) : on ajoute, on ne renumérote jamais.
enum class StationKind : std::uint8_t {
    CartographyTable = 1,
    Workbench = 2,
    Forge = 3,
    Campfire = 4,
    Chest = 5,
    MetalChest = 6,
    SleepingBag = 7, ///< y dormir en fait son point de réapparition
    Terminal = 8,
};

/// Encombrement au sol d'un poste, en 1/256 m : demi-largeur, demi-profondeur, hauteur (d'après
/// les modèles de art/exports/postes). `solid` : on bute dessus.
struct StationSize {
    std::int32_t halfWidth = 0;
    std::int32_t halfDepth = 0;
    std::int32_t height = 0;
    bool solid = true;
};

/// Cases d'un coffre au plus (coffre de métal).
inline constexpr std::size_t kMaxChestSlots = 30;

[[nodiscard]] std::optional<StationKind> stationKindFrom(std::uint8_t value);
/// « workbench », « chest »… (identifiants de data/items.txt) → sorte de poste.
[[nodiscard]] std::optional<StationKind> stationKindOf(std::string_view itemKey);
[[nodiscard]] std::string_view stationItemKey(StationKind kind);
[[nodiscard]] StationSize stationSize(StationKind kind);
/// Nombre de cases de rangement (0 : ce n'est pas un coffre).
[[nodiscard]] std::size_t chestSlotsOf(StationKind kind);
/// Le poste qu'il faut à côté de soi pour ces recettes (rien pour « à la main »).
[[nodiscard]] std::optional<StationKind> stationKindFor(Station station);

} // namespace odyssee::data

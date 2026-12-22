#include "CaveLoot.hpp"

#include <optional>
#include <string_view>

namespace odyssee::server {

namespace {

/// Début de la fin de l'identifiant d'un marqueur → type de ressource posé.
struct LootRule {
    std::string_view prefix;
    std::string_view type;
};

constexpr LootRule kRules[] = {
    {"caisse_vivres", "supply_crate"},
    {"caisse_tech", "tech_crate"},
    {"filon", "ore_vein"},
};

/// Type de ressource que désigne la fin de l'identifiant du marqueur (caisse, filon), ou rien.
std::optional<std::string_view> lootKey(std::string_view id) {
    const std::size_t slash = id.rfind('/');
    const std::string_view what = slash == std::string_view::npos ? id : id.substr(slash + 1);
    for (const LootRule& rule : kRules) {
        if (what.starts_with(rule.prefix)) {
            return rule.type;
        }
    }
    return std::nullopt;
}

} // namespace

std::vector<PlacedResource> caveLoot(std::span<const world::Marker> markers,
                                     const data::ResourceCatalog& types) {
    std::vector<PlacedResource> placed;
    for (const world::Marker& marker : markers) {
        if (marker.kind != world::MarkerKind::Loot) {
            continue;
        }
        const auto key = lootKey(marker.id);
        const data::ResourceDef* type = key ? types.find(*key) : nullptr;
        if (type != nullptr) {
            placed.push_back(PlacedResource{type->id, marker.position, marker.yaw});
        }
    }
    return placed;
}

} // namespace odyssee::server

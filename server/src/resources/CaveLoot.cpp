#include "CaveLoot.hpp"

#include <optional>
#include <string_view>

namespace odyssee::server {

namespace {

/// Caisses, dans l'ordre d'alternance d'une grotte à l'autre.
constexpr std::string_view kCrates[] = {"supply_crate", "tech_crate"};
constexpr std::string_view kVein = "ore_vein";

/// Type de ressource que désigne la fin de l'identifiant du marqueur (caisse, filon), ou rien.
/// `crates` compte les caisses déjà rencontrées, pour alterner leur contenu.
std::optional<std::string_view> lootKey(std::string_view id, std::size_t& crates) {
    const std::size_t slash = id.rfind('/');
    const std::string_view what = slash == std::string_view::npos ? id : id.substr(slash + 1);
    if (what == "caisse") {
        return kCrates[crates++ % std::size(kCrates)];
    }
    if (what.starts_with("filon")) {
        return kVein;
    }
    return std::nullopt;
}

} // namespace

std::vector<PlacedResource> caveLoot(std::span<const world::Marker> markers,
                                     const data::ResourceCatalog& types) {
    std::vector<PlacedResource> placed;
    std::size_t crates = 0;
    for (const world::Marker& marker : markers) {
        if (marker.kind != world::MarkerKind::Loot) {
            continue;
        }
        const auto key = lootKey(marker.id, crates);
        const data::ResourceDef* type = key ? types.find(*key) : nullptr;
        if (type != nullptr) {
            placed.push_back(PlacedResource{type->id, marker.position, marker.yaw});
        }
    }
    return placed;
}

} // namespace odyssee::server

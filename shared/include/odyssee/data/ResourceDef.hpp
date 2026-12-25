#pragma once

#include "odyssee/data/ItemDef.hpp"
#include "odyssee/data/RecipeDef.hpp"

#include <compare>
#include <cstdint>
#include <optional>
#include <string>
#include <string_view>
#include <vector>

namespace odyssee::data {

/// Type de ressource récoltable, désigné par un indice compact attribué au chargement (ordre de
/// data/resources.txt). Il circule sur le réseau (net::kResourceTypeMask) : client et serveur
/// doivent donc lire le même fichier. L'identifiant texte (`tree`) reste la référence stable.
struct ResourceTypeId {
    std::uint8_t value = 0;

    friend auto operator<=>(const ResourceTypeId&, const ResourceTypeId&) = default;
};

/// Types au plus : l'indice tient sur 7 bits dans les drapeaux d'entité (net::kResourceTypeMask).
inline constexpr std::size_t kMaxResourceTypes = 128;

/// Forme provisoire affichée par les clients tant qu'il n'y a pas de modèle 3D.
enum class ResourceShape : std::uint8_t {
    Tree,   ///< tronc (cylindre)
    Rock,   ///< bloc
    Bush,   ///< touffe basse
    Vein,   ///< filon : bloc veiné, plus sombre
    Pebble, ///< caillou posé au sol : se ramasse d'un clic, disparaît puis revient
    Log,    ///< bûche couchée au sol : idem
    Crate,  ///< caisse de survivant (loot des grottes) : s'ouvre à la main
    Cabinet, ///< armoire, frigo ou casier d'une boutique de la ville : se fouille
    Shelf,   ///< rayon de magasin : se fouille
};

/// Vrai pour ce qui se ramasse au sol (caillou, bûche) : invisible une fois pris.
[[nodiscard]] constexpr bool isGroundPickup(ResourceShape shape) {
    return shape == ResourceShape::Pebble || shape == ResourceShape::Log;
}

/// « tree », « rock », « bush », « vein », « pebble », « log », « crate », « cabinet », « shelf » →
/// forme (nullopt si inconnue).
[[nodiscard]] std::optional<ResourceShape> parseResourceShape(std::string_view text);
[[nodiscard]] std::string_view resourceShapeName(ResourceShape shape);

/// Ce que change un outil sur une ressource : la quantité et la durée.
struct ResourceTool {
    ItemId item;                ///< l'outil tenu
    std::uint32_t total = 0;    ///< quantité rapportée par la ressource entière (au moins `hits`)
    std::uint32_t hitTicks = 1; ///< ticks entre deux coups (20 ticks = 1 s)

    friend bool operator==(const ResourceTool&, const ResourceTool&) = default;
};

/// Butin en plus, tiré par le serveur quand la ressource vient d'être vidée.
struct ResourceBonus {
    ItemStack stack;
    std::uint32_t chancePercent = 0; ///< 1 à 100

    friend bool operator==(const ResourceBonus&, const ResourceBonus&) = default;
};

/// Un type de ressource récoltable (arbre, rocher…), tel que lu dans data/resources.txt.
///
/// Règle de récolte : `hits` coups épuisent la ressource, quel que soit l'outil ; elle repousse
/// (pleine) `regrowTicks` plus tard. À la main, chaque coup rapporte `yield`, toutes les
/// `hitTicks` (impossible si `handAllowed` est faux). Un des `tools` a sa propre quantité et sa
/// propre cadence.
struct ResourceDef {
    ResourceTypeId id;
    std::string key;  ///< identifiant texte stable : `tree`
    std::string name; ///< nom affiché (français, UTF-8)
    ResourceShape shape = ResourceShape::Tree;
    ItemStack yield;               ///< objet, et quantité gagnée à chaque coup à la main
    std::uint16_t hits = 1;        ///< coups avant épuisement
    std::uint32_t hitTicks = 1;    ///< ticks entre deux coups, à la main (20 ticks = 1 s)
    std::vector<ResourceTool> tools;    ///< outils qui font mieux que la main (vide : aucun)
    std::vector<ResourceBonus> bonuses; ///< butin rare, chacun tiré à part
    bool handAllowed = true;       ///< récoltable sans outil
    std::uint32_t regrowTicks = 1; ///< durée de repousse une fois épuisée
    std::uint16_t abundance = 0;   ///< poids relatif au placement (0 : jamais placée d'office)
};

} // namespace odyssee::data

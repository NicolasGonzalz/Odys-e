#pragma once

#include "odyssee/data/AttackDef.hpp"
#include "odyssee/data/ItemId.hpp"

#include <cstdint>
#include <optional>
#include <string>
#include <string_view>

namespace odyssee::data {

enum class ItemCategory : std::uint8_t {
    Resource,   ///< matière première ou intermédiaire (bûche, planches, lingot…)
    Tool,       ///< outil tenu en main (hache, pioche, torche…)
    Weapon,     ///< arme
    Ammo,       ///< munitions
    Station,    ///< poste posé dans le monde (établi, forge, coffre…)
    Consumable, ///< se consomme (nourriture, soins, piles…)
    Equipment,  ///< objet porté ou consulté (sac à dos, carte, journal…)
};

/// « resource », « tool »… → catégorie (nullopt si inconnue).
[[nodiscard]] std::optional<ItemCategory> parseItemCategory(std::string_view text);
[[nodiscard]] std::string_view itemCategoryName(ItemCategory category);

/// Description d'un objet, telle que lue dans data/items.txt.
struct ItemDef {
    ItemId id;
    std::string key;            ///< identifiant texte stable : `stone_axe`
    std::string name;           ///< nom affiché (français, UTF-8)
    std::uint16_t maxStack = 1; ///< taille de pile maximale (≥ 1)
    ItemCategory category = ItemCategory::Resource;
    std::string model; ///< modèle 3D, relatif à art/exports, sans extension (vide si aucun)
    /// Consommable ou équipement (gourde) : ce qu'il rend de faim et de soif, en points de %
    /// (0 à 100 ; T047).
    std::uint8_t eat = 0;
    std::uint8_t drink = 0;
    std::uint8_t heal = 0; ///< consommable : vie rendue, en points de % (0 à 100)
    std::uint8_t hurt = 0; ///< vie perdue (viande crue, eau sale), en points de % ; ne tue pas
    /// Ce qu'il apporte dans le sac ou sur soi (docs/GAMEPLAY.md § 8).
    std::uint8_t warmth = 0; ///< vêtement chaud : degrés gagnés (0 à 40)
    std::uint8_t filter = 0; ///< charge qu'il rend au masque à gaz, en points de %
    bool mask = false;       ///< masque à gaz
    /// Récipient (une pile = un objet) : ce qu'il devient une fois vidé, ou rempli à l'eau.
    std::optional<ItemId> leaves;
    std::optional<ItemId> fill;
    /// Outil ou arme qui frappe : son coup (docs/COMBAT.md). Absent : il frappe comme le poing.
    std::optional<AttackDef> attack;
};

/// Le coup donné avec cet objet en main (`item` nul : main vide).
[[nodiscard]] const AttackDef& attackWith(const ItemDef* item);

} // namespace odyssee::data

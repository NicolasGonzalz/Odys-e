#pragma once

// Le coup d'une arme ou d'un outil (docs/COMBAT.md) : dégâts, type, portée, cadence, munition.

#include "odyssee/data/ItemId.hpp"

#include <cstdint>
#include <optional>
#include <string_view>

namespace odyssee::data {

/// Type de dégâts : chaque créature y résiste plus ou moins (les robots au tranchant, par ex.).
enum class DamageType : std::uint8_t {
    Blunt,  ///< contondant : poing, pied-de-biche, torche
    Slash,  ///< tranchant : haches, couteau
    Pierce, ///< perçant : pioches, lance, arc, arbalète
    Bullet, ///< balle : pistolet, fusil à pompe
};

/// « blunt », « slash »… → type (nullopt si inconnu).
[[nodiscard]] std::optional<DamageType> parseDamageType(std::string_view text);
[[nodiscard]] std::string_view damageTypeName(DamageType type);

/// Ce que fait un coup. Unités entières : pas de flottant dans les données de simulation.
struct AttackDef {
    std::uint16_t damage = 0;      ///< PV retirés par coup (par plomb), sur 100 PV de survivant
    DamageType type = DamageType::Blunt;
    std::uint16_t reachCm = 0;     ///< portée, en centimètres
    std::uint16_t cooldownMs = 0;  ///< délai entre deux coups, en millisecondes
    std::uint8_t pellets = 1;      ///< projectiles par tir (fusil à pompe : 8)
    std::optional<ItemId> ammo;    ///< munition consommée à chaque tir (aucune : mêlée)
    std::uint8_t magazine = 0;     ///< tirs avant de recharger (0 : ne se recharge pas)
    std::uint16_t reloadMs = 0;    ///< durée du rechargement, en millisecondes

    friend bool operator==(const AttackDef&, const AttackDef&) = default;
};

/// Main vide, ou objet qui ne sert pas à frapper (marteau, lampe, jumelles…) : le poing.
inline constexpr AttackDef kBareHands{5, DamageType::Blunt, 150, 500, 1, std::nullopt, 0, 0};

} // namespace odyssee::data

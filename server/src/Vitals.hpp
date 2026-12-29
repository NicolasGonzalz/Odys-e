#pragma once

#include "odyssee/net/GameMessages.hpp"

#include <cstdint>

namespace odyssee::server {

/// Réglages des besoins vitaux (T051), provisoires : à ajuster en jouant (docs/GAMEPLAY.md §1).
///
/// Unités : chaque besoin va de 0 à kVitalScale (100 000) ; le pourcentage montré au joueur en
/// est le millième. Les baisses sont données par tick (20 ticks par seconde).
struct VitalsTuning {
    static constexpr std::int32_t kVitalScale = 100'000;

    std::int32_t hungerPerTick = 4;          ///< rassasié → affamé en ~21 min
    std::int32_t thirstPerTick = 6;          ///< désaltéré → assoiffé en ~14 min
    std::int32_t sprintExtraPerTick = 4;     ///< courir creuse la faim et la soif deux fois plus
    std::int32_t starvingDamagePerTick = 25; ///< à 0 de faim ou de soif : -100 % de vie en ~3 min
    std::int32_t regenPerTick = 15;   ///< bien nourri et désaltéré : +100 % de vie en ~5,5 min
    std::int32_t regenAbove = 60'000; ///< faim et soif au-dessus de 60 % pour récupérer
    std::int32_t regenWarmth = 30'000; ///< transi de froid, on ne récupère pas
    std::int32_t regenToxin = 30'000;  ///< intoxiqué non plus
};

inline constexpr VitalsTuning kDefaultVitalsTuning{};

/// Vie d'un survivant, en PV : la base de tous les dégâts (docs/COMBAT.md). Une créature ou un boss
/// en a un multiple (boss : 500 à 600). Le HUD montre ces PV en % : 1 PV = 1 %.
inline constexpr std::int32_t kSurvivorHealth = 100;
inline constexpr std::int32_t kUnitsPerHealthPoint = VitalsTuning::kVitalScale / kSurvivorHealth;

/// Composant : vie, faim et soif d'une entité vivante (les joueurs ; les créatures plus tard).
struct Vitals {
    std::int32_t health = VitalsTuning::kVitalScale;
    std::int32_t hunger = VitalsTuning::kVitalScale; ///< kVitalScale = rassasié
    std::int32_t thirst = VitalsTuning::kVitalScale;
    std::int32_t warmth = VitalsTuning::kVitalScale; ///< 0 = gelé (survival/Exposure.hpp)
    std::int32_t toxin = 0;                          ///< kVitalScale = empoisonné

    friend bool operator==(const Vitals&, const Vitals&) = default;
};

/// Un tick de besoins : la faim et la soif baissent (plus vite en courant) ; à zéro, la vie
/// baisse ; bien nourri, elle remonte. Tout reste entre 0 et kVitalScale. Déterministe.
[[nodiscard]] Vitals stepVitals(Vitals vitals, bool sprinting,
                                const VitalsTuning& tuning = kDefaultVitalsTuning);

/// Retire `points` PV (jamais en dessous de 0) ; à 0, le survivant meurt (docs/GAMEPLAY.md).
[[nodiscard]] Vitals takeDamage(Vitals vitals, std::uint32_t points);

/// Ajoute `points` de poison (0 à 100), d'un coup ; à l'air pur, il s'en va ensuite tout seul.
[[nodiscard]] Vitals poison(Vitals vitals, std::uint32_t points);

/// Une jauge en pourcentage, arrondie vers le haut.
[[nodiscard]] std::uint8_t toPercent(std::int32_t value);

/// Ce que le joueur voit, en pourcentage (arrondi vers le haut : 0 % veut dire vraiment vide).
[[nodiscard]] net::OwnVitals toOwnVitals(const Vitals& vitals);

} // namespace odyssee::server

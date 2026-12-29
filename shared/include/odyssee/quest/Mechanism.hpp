#pragma once

#include "odyssee/quest/Milestone.hpp"

#include <array>
#include <cstdint>
#include <optional>
#include <span>
#include <string_view>

namespace odyssee::quest {

/// Ce qui fait avancer la trame.
enum class MechanismKind : std::uint8_t {
    Relic,  ///< morceau de clé au sol, là où son boss est tombé
    Craft,  ///< ce qu'on fabrique : une recette (« milestone » dans data/recipes.txt)
    Switch, ///< disjoncteur, socle, levier : à une place de la carte
    Keypad, ///< pavé d'un bunker : s'ouvre avec son code, écrit quelque part en ville (data/story.txt)
    Ride,   ///< wagon : emmène ceux qui sont dedans à l'autre bout, autant de fois qu'on veut
};

/// Ce qu'un mécanisme prend dans le sac de celui qui l'actionne.
struct Cost {
    std::string_view item; ///< clé de data/items.txt
    std::uint16_t count = 0;
};

struct Mechanism {
    std::string_view id{}; ///< marqueur de la carte (MarkerKind::Mechanism), boss qui laisse le morceau, ou clé de l'étape fabriquée
    MechanismKind kind = MechanismKind::Switch;
    Milestone grants = Milestone::ShelterPower;
    Milestones needs{}; ///< sans quoi il refuse
    std::array<Cost, 2> costs{};
    std::string_view leadsTo{}; ///< Ride : le mécanisme de l'autre bout
    std::uint16_t code = 0;     ///< Keypad : quatre chiffres
};

/// Le rang d'un mécanisme est son numéro sur le réseau : ajouter à la fin.
[[nodiscard]] std::span<const Mechanism> mechanisms();
[[nodiscard]] const Mechanism* mechanismAt(std::size_t rank);
/// Le rang du mécanisme de ce marqueur ou de ce boss.
[[nodiscard]] std::optional<std::uint8_t> mechanismOf(std::string_view id);

/// Ce qu'il faut avoir franchi avant d'atteindre cette étape.
[[nodiscard]] Milestones needsOf(Milestone step);

inline constexpr std::uint16_t kMaxCode = 9999;

/// Un wagon part quand on l'actionne ; ses passagers sont ceux qui se tiennent à moins de kRideReach.
inline constexpr std::uint32_t kRideTicks = 100; ///< cinq secondes : en plein tunnel (godot/scripts/quest/ride_view.gd)
inline constexpr std::int32_t kRideReach = 6 * 256;

/// À portée de main : 1/256 m, à plat puis en hauteur.
inline constexpr std::int32_t kUseReach = 640;
inline constexpr std::int32_t kUseHeight = 640;
[[nodiscard]] bool isWithinUse(const std::array<std::int32_t, 3>& feet, const std::array<std::int32_t, 3>& place);

} // namespace odyssee::quest

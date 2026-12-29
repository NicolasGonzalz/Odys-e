#pragma once

#include <array>
#include <cstddef>
#include <cstdint>
#include <string_view>

namespace odyssee::net {

/// Ce que fait un animal : son rang circule dans les drapeaux de l'entité (kAnimalMoveMask). Valeurs
/// figées.
enum class AnimalMove : std::uint8_t {
    Idle,
    Alert,
    Graze,
    Threat,
    Howl,
    Walk,
    Trot,
    Run,
    Attack,
    Hurt,
    Dead,
    TakeOff,
    Fly,
    Glide,
    Land,
    Fall,
};

/// Le nom de chaque mouvement dans art/exports/faune/<animal>.json.
inline constexpr std::array<std::string_view, 16> kAnimalMoveNames{
    "repos", "alerte",  "broute", "menace", "hurle", "marche", "trot",  "course",
    "attaque", "touche", "mort",  "envol",  "vol",   "plane",  "atterrit", "tombe"};

[[nodiscard]] constexpr std::string_view nameOf(AnimalMove move) {
    return kAnimalMoveNames[static_cast<std::size_t>(move)];
}

} // namespace odyssee::net

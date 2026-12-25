#pragma once

#include "boss/Boss.hpp"
#include "boss/Spot.hpp"

#include "odyssee/core/Config.hpp"
#include "odyssee/data/CreatureDef.hpp"
#include "odyssee/net/AnimalMove.hpp"
#include "odyssee/net/GameMessages.hpp"
#include "odyssee/sim/Terrain.hpp"

#include <algorithm>
#include <array>
#include <cstddef>
#include <cstdint>
#include <optional>
#include <random>
#include <span>

namespace odyssee::server {

using net::AnimalMove;

[[nodiscard]] constexpr std::uint32_t ticksOf(double seconds) {
    return static_cast<std::uint32_t>(seconds * kTickRate + 0.5);
}

/// Les joueurs voient les animaux avec ce retard (interpolation, réseau) : on juge leurs coups sur la
/// position d'alors.
inline constexpr std::size_t kSeenLateTicks = 4;

/// Le temps d'une entaille : on ne dépèce pas plus vite que le geste (godot, CarveGesture).
inline constexpr std::uint32_t kCarveTicks = ticksOf(0.7);

/// Qui dépèce une carcasse, et depuis quand.
struct Carving {
    std::uint8_t cuts = 0;      ///< entailles faites, celle en cours comprise
    std::uint32_t ticks = 0;    ///< avant la fin de l'entaille en cours
    net::PlayerId by = 0;
    bool blade = false;         ///< la dernière entaille est faite à la lame
};

/// Un animal vivant (ou sa carcasse), tel que le serveur le fait vivre.
struct Animal {
    net::EntityId id = 0;
    const data::CreatureDef* kind = nullptr; ///< dans le catalogue du FaunaField
    Spot home;                               ///< centre du territoire de son troupeau
    Spot at;                                 ///< pour un oiseau en vol, z compris
    double yaw = 0.0;

    AnimalMove move = AnimalMove::Idle;
    std::uint32_t ticks = 0; ///< depuis le début du mouvement
    std::uint32_t lasts = 0; ///< durée voulue du mouvement, selon ce qu'il fait
    std::int32_t health = 1;
    Carving carving; ///< carcasse

    Spot goal;                            ///< où il va
    std::optional<net::PlayerId> target;  ///< qui il chasse ou menace
    std::uint32_t scaredTicks = 0;        ///< temps de fuite restant
    std::uint32_t boldTicks = 0;          ///< fierce, hunter : depuis qu'il a quelqu'un en vue
    double fallSpeed = 0.0;               ///< oiseau touché en vol
    std::array<Spot, kSeenLateTicks + 1> trail{}; ///< ses dernières positions, la plus récente d'abord

    void play(AnimalMove next, double seconds = 0.0) {
        move = next;
        ticks = 0;
        lasts = ticksOf(seconds);
    }
    [[nodiscard]] bool done() const { return ticks >= lasts; }
    [[nodiscard]] bool dead() const {
        return move == AnimalMove::Dead || move == AnimalMove::Fall;
    }
    [[nodiscard]] bool airborne() const {
        return move == AnimalMove::TakeOff || move == AnimalMove::Fly ||
               move == AnimalMove::Glide || move == AnimalMove::Land;
    }
    /// Marche (0), trot (1), course (2), en m/s.
    [[nodiscard]] double pace(std::size_t gait) const { return kind->paceCm[gait] / 100.0; }
    [[nodiscard]] double roam() const { return kind->roamCm / 100.0; }
    [[nodiscard]] double sight() const { return kind->sightCm / 100.0; }
    [[nodiscard]] const Spot& shownAt() const { return trail.back(); }
};

/// Ce qui entoure un animal pendant un tick.
struct Surroundings {
    std::span<const Fighter> fighters;
    const sim::Terrain& terrain;
    std::minstd_rand& dice;
    bool night = false; ///< les chasseurs en profitent

    [[nodiscard]] double draw(double least, double most) const {
        return std::uniform_real_distribution<double>(least, most)(dice);
    }
    [[nodiscard]] bool chance(double odds) const { return draw(0.0, 1.0) < odds; }
    [[nodiscard]] const Fighter* find(std::optional<net::PlayerId> id) const {
        const auto found = std::ranges::find_if(fighters, [&](const Fighter& f) { return f.id == id; });
        return found == fighters.end() ? nullptr : &*found;
    }
};

} // namespace odyssee::server

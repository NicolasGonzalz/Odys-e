#pragma once

#include "boss/SentinelMoves.hpp"
#include "boss/Spot.hpp"

#include "odyssee/net/ControlMessages.hpp"
#include "odyssee/net/GameMessages.hpp"

#include <array>
#include <cstdint>
#include <optional>
#include <random>

namespace odyssee::server {

/// Un survivant vu par un boss ou un animal : où il est et comment il se tient. Copié à chaque tick.
struct Fighter {
    net::PlayerId id = 0;
    Spot feet;
    bool grounded = true;
    bool crouched = false;
    bool sprinting = false;
};

/// Ce qu'un boss inflige à un joueur pendant un tick : des PV, et une poussée (m/s).
struct Blow {
    net::PlayerId player = 0;
    std::uint32_t damage = 0;
    double pushYaw = 0.0;
    double pushSpeed = 0.0;
    double liftSpeed = 0.0;
};

/// La Sentinelle des Portes (docs/BOSS.md), telle que le serveur la fait vivre.
struct Sentinel {
    net::EntityId id = net::kFirstBossEntity;
    Spot home; ///< là où elle dort
    double homeYaw = 0.0;
    Spot at;
    double yaw = 0.0;

    SentinelMove move = SentinelMove::Asleep;
    std::uint32_t ticks = 0; ///< depuis le début du mouvement

    std::int32_t health = 0;
    std::int32_t maxHealth = 0;
    std::uint8_t lastQuarter = 4; ///< quarts de vie restants : elle chancelle quand il en part un

    std::optional<net::PlayerId> target;
    Spot lastSeen;                 ///< dernière position connue de la cible
    std::uint32_t unseenTicks = 0; ///< depuis qu'elle ne la voit plus
    std::uint32_t aloneTicks = 0;  ///< depuis qu'il n'y a plus personne autour d'elle
    std::uint32_t pauseTicks = 0;  ///< repos avant la prochaine attaque
    std::uint32_t attacksSinceVent = 0;
    SentinelMove lastAttack = SentinelMove::Idle;
    bool spotted = false; ///< le balayage vient de trouver quelqu'un
    bool disturbed = false; ///< frappée pendant son sommeil
    bool stunned = false; ///< la charge a fini dans un mur : elle surchauffe

    Spot waveCenter;                 ///< onde de choc du coup de bouclier
    double chargeLeft = 0.0;         ///< mètres de charge restants
    std::uint8_t alreadyHit = 0;     ///< joueurs déjà touchés par ce coup (bit n = joueur n)
    std::minstd_rand dice{20261225}; ///< tirages de l'IA : mêmes parties, mêmes tests

    void play(SentinelMove next) {
        move = next;
        ticks = 0;
        alreadyHit = 0;
    }
    [[nodiscard]] bool finished() const { return ticks >= lengthOf(move); }
    [[nodiscard]] bool fighting() const {
        return move != SentinelMove::Asleep && move != SentinelMove::Death;
    }
    /// Vrai la première fois qu'il est touché par le coup en cours.
    bool marks(net::PlayerId player) {
        const auto bit = static_cast<std::uint8_t>(1U << player);
        const bool fresh = (alreadyHit & bit) == 0;
        alreadyHit = static_cast<std::uint8_t>(alreadyHit | bit);
        return fresh;
    }
};

/// L'arène : au-delà, elle ne poursuit plus.
inline constexpr double kArenaRadius = 48.0;
/// Plus personne à cette distance de chez elle : elle abandonne et retourne dormir.
inline constexpr double kGiveUpRadius = 75.0;

} // namespace odyssee::server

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
    std::uint32_t toxin = 0; ///< points de poison (0 à 100)
    bool gas = false;        ///< un gaz : le masque l'arrête
};

/// La carrure d'un boss, en mètres : ce qui le bloque, ce qu'il voit, où on le touche. Son corps est un segment, de `tail` à
/// `nose` le long de son cap, épaissi d'un rayon : un cercle pour une silhouette ronde, un ovale pour un fourgon.
struct BossShape {
    double nose = 0.0;         ///< bout avant du segment, devant son centre
    double tail = 0.0;         ///< bout arrière (négatif : derrière lui)
    double radius = 1.6;       ///< son corps, contre les murs
    double height = 8.5;
    double stride = 1.0;       ///< il enjambe ce qui est plus bas (clôture, petit rocher)
    double eye = 7.2;          ///< hauteur de son regard
    double elbowRoom = 3.2;    ///< on ne se tient pas dans ses jambes
    double strikeRadius = 2.0; ///< là où portent les coups des joueurs
    double strikeHeight = 8.5;
    double floor = 8.0;        ///< écart de hauteur au-delà duquel on est à un autre étage
};

/// Ce que tous les boss ont en commun, tels que le serveur les fait vivre (docs/BOSS.md).
struct Boss {
    net::EntityId id = net::kFirstBossEntity;
    BossShape shape;
    Spot home; ///< là où il dort
    double homeYaw = 0.0;
    Spot at;
    double yaw = 0.0;
    std::uint32_t ticks = 0; ///< depuis le début du mouvement

    std::int32_t health = 0;
    std::int32_t maxHealth = 0;
    std::uint8_t lastQuarter = 4; ///< quarts de vie restants : il chancelle quand il en part un

    std::optional<net::PlayerId> target;
    Spot lastSeen;                 ///< dernière position connue de la cible
    std::uint32_t unseenTicks = 0; ///< depuis qu'il ne la voit plus
    std::uint32_t aloneTicks = 0;  ///< depuis qu'il n'y a plus personne autour de lui
    std::uint32_t pauseTicks = 0;  ///< repos avant la prochaine attaque
    bool disturbed = false;        ///< frappé pendant son sommeil
    bool stunned = false;          ///< sa charge a fini dans un mur
    double chargeLeft = 0.0;       ///< mètres de charge restants
    double detourYaw = 0.0;        ///< cap du contournement en cours
    double detourSide = 1.0;       ///< le côté par lequel il contourne
    std::uint32_t detourTicks = 0; ///< ce qu'il en reste ; 0 : tout droit vers son but
    std::minstd_rand dice{20261225}; ///< tirages de l'IA : mêmes parties, mêmes tests

    /// Sous 40 % de vie, il enchaîne.
    [[nodiscard]] bool isFurious() const { return health * 5 < maxHealth * 2; }
};

/// Vrai la première fois que ce joueur est touché ; `hit` retient qui l'a été (bit n = joueur n).
inline bool marks(std::uint8_t& hit, net::PlayerId player) {
    const auto bit = static_cast<std::uint8_t>(1U << player);
    const bool fresh = (hit & bit) == 0;
    hit = static_cast<std::uint8_t>(hit | bit);
    return fresh;
}

/// La Sentinelle des Portes.
struct Sentinel : Boss {
    SentinelMove move = SentinelMove::Asleep;
    std::uint32_t attacksSinceVent = 0;
    SentinelMove lastAttack = SentinelMove::Idle;
    bool spotted = false;        ///< le balayage vient de trouver quelqu'un
    Spot waveCenter;             ///< onde de choc du coup de bouclier
    std::uint8_t alreadyHit = 0; ///< joueurs déjà touchés par ce coup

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
    bool marks(net::PlayerId player) { return server::marks(alreadyHit, player); }
};

/// L'arène : au-delà, elle ne poursuit plus.
inline constexpr double kArenaRadius = 48.0;
/// Plus personne à cette distance de chez elle : elle abandonne et retourne dormir.
inline constexpr double kGiveUpRadius = 75.0;

} // namespace odyssee::server

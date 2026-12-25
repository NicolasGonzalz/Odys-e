#pragma once

#include "boss/Boss.hpp"

#include "odyssee/core/Config.hpp"
#include "odyssee/net/GameEvents.hpp"

#include <array>
#include <vector>

namespace odyssee::server {

/// Un boss et ce que le monde retient à son sujet, en plus de son corps.
struct BossLair {
    Sentinel boss;
    /// Dernière vie annoncée à chaque joueur (maxHealth à 0 : aucun combat affiché).
    std::array<net::BossStatus, kMaxPlayers> told{};
};

/// Sa carcasse reste là 2 minutes, puis il dort de nouveau dans sa tanière 30 minutes après sa mort.
inline constexpr std::uint32_t kCarcassTicks = 120 * kTickRate;
inline constexpr std::uint32_t kRespawnTicks = 1800 * kTickRate;

/// Ajoute le boss à un snapshot s'il est assez près (kBossSightRadius) et s'il a encore un corps.
inline constexpr double kBossSightRadius = 260.0;
void appendBoss(const BossLair& lair, const std::array<std::int32_t, 3>& around,
                std::vector<net::EntityState>& entities);

} // namespace odyssee::server

#pragma once

#include "boss/Spot.hpp"

#include "odyssee/net/GameMessages.hpp"

#include <array>
#include <cstdint>
#include <optional>
#include <string_view>
#include <vector>

namespace odyssee::server {

/// Un boss déjà à sa place dans le monde, mais qui ne se bat pas encore : on le voit, on ne le traverse
/// pas, il n'attaque pas et rien ne le blesse. Il disparaît d'ici quand son combat est écrit (docs/BOSS.md).
struct WaitingBoss {
    net::EntityId id = net::kFirstBossEntity;
    std::uint8_t species = 0; ///< bits kBossSpeciesShift des drapeaux réseau
    double room = 0.0;        ///< on ne s'en approche pas plus (m)
    Spot at;
    double yaw = 0.0;
};

/// Le boss de ce marqueur de carte ; rien si le jeu n'a pas encore son corps, ou s'il se combat déjà.
[[nodiscard]] std::optional<WaitingBoss> waitingBossOf(std::string_view marker);

/// Ajoute le boss à un snapshot s'il est assez près.
void appendWaitingBoss(const WaitingBoss& boss, const std::array<std::int32_t, 3>& around,
                       std::vector<net::EntityState>& entities);

} // namespace odyssee::server

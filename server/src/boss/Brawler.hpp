#pragma once

#include "boss/BrawlerSheet.hpp"

#include <array>
#include <cstdint>

namespace odyssee::server {

/// Un boss décrit par sa fiche : la Mère des marais, le Décontamineur, le Fourgon U-12, le Foreur.
struct Brawler : Boss {
    const BrawlerSheet* sheet = nullptr;
    std::uint8_t move = common_move::Asleep;
    const BossAttackDef* attack = nullptr; ///< l'attaque en cours, ou la dernière
    std::uint32_t attacksSinceOpen = 0;
    std::int32_t hurtInAttack = 0; ///< dégâts reçus depuis le début de l'attaque
    std::array<std::uint8_t, kMaxBossBlows> alreadyHit{}; ///< par coup de la fiche

    void play(std::uint8_t next) {
        move = next;
        ticks = 0;
        alreadyHit.fill(0);
    }
    [[nodiscard]] bool finished() const { return ticks >= sheet->ticksOf(move); }
};

/// Il dort en `home`, tourné vers `yaw` (radians).
[[nodiscard]] Brawler sleepingBrawler(const BrawlerSheet& sheet, const Spot& home, double yaw,
                                      net::EntityId id);

} // namespace odyssee::server

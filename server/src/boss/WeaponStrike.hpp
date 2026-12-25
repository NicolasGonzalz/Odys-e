#pragma once

#include "boss/Brawler.hpp"

#include "odyssee/data/AttackDef.hpp"
#include "odyssee/net/GameEvents.hpp"
#include "odyssee/sim/Movement.hpp"
#include "odyssee/sim/Terrain.hpp"

#include <cstdint>
#include <optional>

namespace odyssee::server {

/// Un coup de joueur qui atteint un boss.
struct BossStrike {
    std::int32_t damage = 0;
    net::BossHitKind kind = net::BossHitKind::Armor;
};

/// Le coup `attack` d'un joueur (docs/COMBAT.md) contre la Sentinelle : std::nullopt s'il ne l'atteint
/// pas. Au corps à corps, à portée et devant lui ; à distance, sur la ligne de son regard. Sur le
/// blindage il fait peu ; réacteur ouvert et de face, il fait mal ; pendant une charge, le bouclier
/// arrête tout ce qui vient de devant.
[[nodiscard]] std::optional<BossStrike> strikeSentinel(const Sentinel& boss,
                                                       const sim::PlayerState& player,
                                                       const data::AttackDef& attack,
                                                       const sim::Terrain& terrain);

/// Le même coup contre un boss à fiche : selon sa peau (BrawlerSheet::armor, resistances) et l'endroit d'où il
/// vient. Dans son point faible ouvert, tout passe ; un point faible toujours exposé en laisse passer un peu moins.
[[nodiscard]] std::optional<BossStrike> strikeBrawler(const Brawler& boss,
                                                      const sim::PlayerState& player,
                                                      const data::AttackDef& attack,
                                                      const sim::Terrain& terrain);

} // namespace odyssee::server

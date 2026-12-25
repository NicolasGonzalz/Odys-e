#include "boss/WaitingBoss.hpp"

#include "boss/BossLair.hpp"

#include <algorithm>

namespace odyssee::server {

namespace {

struct Kind {
    std::string_view marker;
    std::uint8_t species;
    double room;
};

/// Les espèces suivent l'ordre de BODIES dans godot/scripts/boss/bosses_view.gd (0 : la Sentinelle).
constexpr std::array<Kind, 4> kKinds{{
    {"mere_des_marais", 1, 3.6},
    {"decontamineur", 2, 1.6},
    {"gardien_recrutement", 3, 3.2},
    {"foreur", 4, 5.5},
}};

} // namespace

std::optional<WaitingBoss> waitingBossOf(std::string_view marker) {
    const auto* const kind = std::ranges::find(kKinds, marker, &Kind::marker);
    if (kind == kKinds.end()) {
        return std::nullopt;
    }
    WaitingBoss boss;
    boss.species = kind->species;
    boss.room = kind->room;
    return boss;
}

void appendWaitingBoss(const WaitingBoss& boss, const std::array<std::int32_t, 3>& around,
                       std::vector<net::EntityState>& entities) {
    if (entities.size() >= kMaxSnapshotEntities ||
        flatDistance(toSpot(around), boss.at) > kBossSightRadius) {
        return;
    }
    const auto flags = static_cast<std::uint8_t>(boss.species << net::kBossSpeciesShift);
    entities.push_back(
        {boss.id, net::EntityKind::Boss, toUnits(boss.at), toYawUnits(boss.yaw), flags});
}

} // namespace odyssee::server

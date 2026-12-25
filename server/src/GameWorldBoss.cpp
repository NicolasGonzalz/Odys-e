// Les boss dans le monde (docs/BOSS.md) : les faire vivre, appliquer leurs coups, annoncer leur vie.
#include "GameWorld.hpp"

#include "boss/SentinelAttacks.hpp"
#include "boss/SentinelBrain.hpp"

#include "odyssee/core/Log.hpp"

#include <algorithm>
#include <array>
#include <cmath>
#include <string_view>

namespace odyssee::server {

namespace {

constexpr log::Logger kLog{"boss"};

constexpr std::string_view kSentinelMarker = "sentinelle_portes";
constexpr std::uint8_t kSentinelSpecies = 0; ///< bits kBossSpeciesShift des drapeaux réseau
constexpr double kFightRadius = 90.0;        ///< autour de sa tanière : qui participe au combat
constexpr double kSameFloor = 4.0;           ///< écart de hauteur au-delà duquel un boss en attente ne gêne pas
constexpr double kElbowRoom = 3.2;           ///< on ne se tient pas entre ses jambes

/// Ce qu'elle laisse, en attendant la Clé de Porte et un vrai butin (boucle de jeu à revoir).
struct Spoil {
    std::string_view item;
    std::uint16_t count;
};
constexpr std::array<Spoil, 3> kSpoils{{{"ingot", 12}, {"gun_part", 4}, {"battery", 2}}};

std::int16_t toVelocityUnits(double metersPerSecond) {
    return static_cast<std::int16_t>(
        std::lround(metersPerSecond * net::kPositionUnitsPerMeter / kTickRate));
}

} // namespace

void appendBoss(const BossLair& lair, const std::array<std::int32_t, 3>& around,
                std::vector<net::EntityState>& entities) {
    const Sentinel& boss = lair.boss;
    const bool gone = boss.move == SentinelMove::Death && boss.ticks > kCarcassTicks;
    if (gone || entities.size() >= kMaxSnapshotEntities ||
        flatDistance(toSpot(around), boss.at) > kBossSightRadius) {
        return;
    }
    const auto flags = static_cast<std::uint8_t>((kSentinelSpecies << net::kBossSpeciesShift) |
                                                 static_cast<std::uint8_t>(boss.move));
    entities.push_back(
        {boss.id, net::EntityKind::Boss, toUnits(boss.at), toYawUnits(boss.yaw), flags});
}

void GameWorld::addBosses(std::span<const world::Marker> markers) {
    for (const world::Marker& marker : markers) {
        if (marker.id != kSentinelMarker) {
            placeWaitingBoss(marker);
            continue;
        }
        const auto id = static_cast<net::EntityId>(net::kFirstBossEntity + _bosses.size() +
                                                      _waitingBosses.size());
        const double yaw = net::dequantizeYaw(marker.yaw) * kDegree;
        _bosses.push_back({sleepingSentinel(toSpot(marker.position), yaw, id), {}});
    }
}

void GameWorld::placeWaitingBoss(const world::Marker& marker) {
    auto boss = waitingBossOf(marker.id);
    if (!boss) {
        return;
    }
    boss->id = static_cast<net::EntityId>(net::kFirstBossEntity + _bosses.size() +
                                          _waitingBosses.size());
    boss->at = toSpot(marker.position);
    boss->yaw = net::dequantizeYaw(marker.yaw) * kDegree;
    _waitingBosses.push_back(*boss);
}

void GameWorld::stepWaitingBosses() {
    for (const WaitingBoss& boss : _waitingBosses) {
        for (const Fighter& fighter : fightersAround(boss.at, boss.room)) {
            if (std::abs(fighter.feet.z - boss.at.z) < kSameFloor) { // au-dessus de sa cave, on passe
                crowdOut(boss.at, boss.yaw, boss.room, fighter);
            }
        }
    }
}

void GameWorld::stepBosses() {
    for (BossLair& lair : _bosses) {
        stepLair(lair, fightersAround(lair.boss.home, kFightRadius));
        tellHealth(lair);
    }
    stepWaitingBosses();
}

void GameWorld::stepLair(BossLair& lair, std::span<const Fighter> fighters) {
    Sentinel& boss = lair.boss;
    thinkSentinel(boss, fighters, _movement);
    for (const Blow& blow : sentinelBlows(boss, fighters, _movement)) {
        receiveBlow(blow, boss.at);
    }
    for (const Fighter& fighter : fighters) {
        crowdOut(boss.at, boss.yaw, kElbowRoom, fighter);
    }
    if (boss.move == SentinelMove::Death && boss.ticks == lengthOf(SentinelMove::Death)) {
        dropSpoils(boss);
    }
    if (boss.move == SentinelMove::Death && boss.ticks > kRespawnTicks) {
        boss = sleepingSentinel(boss.home, boss.homeYaw, boss.id);
    }
}

std::vector<Fighter> GameWorld::fightersAround(const Spot& center, double radius) const {
    std::vector<Fighter> fighters;
    for (net::PlayerId id = 0; id < kMaxPlayers; ++id) {
        const Motion* motion = motionComponentOf(id);
        if (motion == nullptr) {
            continue;
        }
        const Spot feet = toSpot(motion->state.position);
        if (flatDistance(center, feet) < radius) {
            fighters.push_back({id, feet, motion->state.has(sim::kGrounded),
                                motion->state.has(sim::kCrouched), motion->state.has(sim::kSprinting)});
        }
    }
    return fighters;
}

void GameWorld::receiveBlow(const Blow& blow, const Spot& attacker) {
    const ecs::Entity entity = *_players[blow.player];
    Vitals& vitals = *_registry.get<Vitals>(entity);
    vitals = takeDamage(vitals, blow.damage);

    sim::PlayerState& state = _registry.get<Motion>(entity)->state;
    if (blow.pushSpeed > 0.0) { // projeté : le client reprend cette vitesse dans sa prédiction
        state.velocity = {toVelocityUnits(blow.pushSpeed * std::cos(blow.pushYaw)),
                          toVelocityUnits(blow.pushSpeed * std::sin(blow.pushYaw)),
                          toVelocityUnits(blow.liftSpeed)};
        state.flags = static_cast<std::uint8_t>(state.flags & ~sim::kGrounded);
    }
    const auto damage = static_cast<std::uint8_t>(std::min<std::uint32_t>(blow.damage, 255));
    _outbox[blow.player].push_back(
        net::PlayerHurt{damage, toYawUnits(headingTo(toSpot(state.position), attacker))});
}

void GameWorld::crowdOut(const Spot& center, double yaw, double room,
                         const Fighter& fighter) {
    sim::PlayerState& state = _registry.get<Motion>(*_players[fighter.id])->state;
    const Spot feet = toSpot(state.position);
    const double distance = flatDistance(center, feet);
    if (distance >= room || std::abs(feet.z - center.z) > 8.0) {
        return;
    }
    const double away = distance > 0.01 ? headingTo(center, feet) : yaw;
    Spot out = moved(center, away, room);
    out.z = feet.z;
    auto to = toUnits(out);
    // Jamais dans un mur, ni sous le relief d'une pente.
    const std::int32_t ground = _movement.groundBelow(to[0], to[1], to[2] + 256);
    if (ground == sim::kNoGround || _movement.isSolid(to[0], to[1], to[2] + 64, to[2] + 460)) {
        return;
    }
    to[2] = std::max(to[2], ground);
    state.position = to;
}

void GameWorld::tellHealth(BossLair& lair) {
    const Sentinel& boss = lair.boss;
    const bool shown = boss.move != SentinelMove::Asleep;
    for (net::PlayerId id = 0; id < kMaxPlayers; ++id) {
        const Motion* motion = motionComponentOf(id);
        if (motion == nullptr) {
            lair.told[id] = {}; // parti : le prochain à prendre sa place repart de zéro
            continue;
        }
        const bool near = flatDistance(boss.home, toSpot(motion->state.position)) < kFightRadius;
        net::BossStatus status{boss.id, 0, 0};
        if (shown && near) {
            status.health = static_cast<std::uint16_t>(boss.health);
            status.maxHealth = static_cast<std::uint16_t>(boss.maxHealth);
        }
        const bool same = lair.told[id].health == status.health &&
                          lair.told[id].maxHealth == status.maxHealth;
        if (!same) {
            lair.told[id] = status;
            _outbox[id].push_back(status);
        }
    }
}

void GameWorld::dropSpoils(const Sentinel& boss) {
    BagContents contents;
    std::size_t slot = 0;
    for (const Spoil& spoil : kSpoils) {
        if (const auto item = _catalog.findItem(spoil.item)) {
            contents.slots[slot++] = {item->value, spoil.count};
        }
    }
    const Spot front = moved(boss.at, boss.yaw, 5.0);
    (void)_bags.drop(_registry, toUnits(front), contents);
    kLog.info("la Sentinelle des Portes est vaincue");
}

} // namespace odyssee::server

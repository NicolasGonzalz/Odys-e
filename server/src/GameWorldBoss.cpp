// Les boss dans le monde (docs/BOSS.md) : les faire vivre, appliquer leurs coups, annoncer leur vie.
#include "GameWorld.hpp"

#include "boss/BossBody.hpp"

#include "odyssee/core/Log.hpp"
#include "odyssee/sim/Replication.hpp"

#include <algorithm>
#include <array>
#include <cmath>
#include <string_view>

namespace odyssee::server {

namespace {

constexpr log::Logger kLog{"boss"};

constexpr double kFightRadius = 90.0;        ///< autour de sa tanière : qui participe au combat

std::int16_t toVelocityUnits(double metersPerSecond) {
    return static_cast<std::int16_t>(
        std::lround(metersPerSecond * net::kPositionUnitsPerMeter / kTickRate));
}

} // namespace

void GameWorld::addBosses(std::span<const world::Marker> markers) {
    for (const world::Marker& marker : markers) {
        const auto id = static_cast<net::EntityId>(net::kFirstBossEntity + _bosses.size());
        const double yaw = net::dequantizeYaw(marker.yaw) * kDegree;
        if (auto lair = lairOf(marker.id, toSpot(marker.position), yaw, id)) {
            _bosses.push_back(std::move(*lair));
        }
    }
}

void GameWorld::stepBosses() {
    for (BossLair& lair : _bosses) {
        stepLair(lair, fightersAround(bodyOf(lair).home, kFightRadius));
        tellHealth(lair);
        tellArena(lair);
    }
    refreshEnclosures();
}

void GameWorld::stepLair(BossLair& lair, std::span<const Fighter> fighters) {
    const Boss& boss = bodyOf(lair);
    think(lair, fighters, _movement);
    for (const Blow& blow : blowsOf(lair, fighters, _movement)) {
        receiveBlow(blow, boss.at);
    }
    for (const Fighter& fighter : fighters) {
        crowdOut(boss, fighter);
    }
    if (isDropping(lair)) {
        dropSpoils(lair);
    }
    if (isDead(lair) && boss.ticks > kRespawnTicks) {
        sleepAgain(lair);
    }
    closeOrOpen(lair, fighters);
}

void GameWorld::refreshEnclosures() {
    std::vector<sim::Enclosure> closed;
    for (const BossLair& lair : _bosses) {
        if (lair.closed) {
            closed.push_back(enclosureOf(lair));
        }
    }
    _movement.setEnclosures(std::move(closed));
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
    const bool filtered = blow.gas && isMasked(blow.player);
    const std::uint32_t lost = filtered ? 0 : blow.damage;
    Vitals& vitals = *_registry.get<Vitals>(entity);
    vitals = takeDamage(vitals, lost);
    if (!filtered) {
        vitals = poison(vitals, blow.toxin);
    }

    sim::PlayerState& state = _registry.get<Motion>(entity)->state;
    if (blow.pushSpeed > 0.0) { // projeté : le client reprend cette vitesse dans sa prédiction
        state.velocity = {toVelocityUnits(blow.pushSpeed * std::cos(blow.pushYaw)),
                          toVelocityUnits(blow.pushSpeed * std::sin(blow.pushYaw)),
                          toVelocityUnits(blow.liftSpeed)};
        state.flags = static_cast<std::uint8_t>(state.flags & ~sim::kGrounded);
    }
    const auto damage = static_cast<std::uint8_t>(std::min<std::uint32_t>(lost, 255));
    if (damage == 0) {
        return; // le masque a tout arrêté
    }
    _outbox[blow.player].push_back(
        net::PlayerHurt{damage, toYawUnits(headingTo(toSpot(state.position), attacker))});
}

/// Vrai si son masque à gaz filtre l'air en ce moment.
bool GameWorld::isMasked(net::PlayerId player) const {
    const Exposure& exposure = *_registry.get<Exposure>(*_players[player]);
    return exposure.mask.worn && exposure.mask.filter > 0;
}

void GameWorld::crowdOut(const Boss& boss, const Fighter& fighter) {
    sim::PlayerState& state = _registry.get<Motion>(*_players[fighter.id])->state;
    const Spot feet = toSpot(state.position);
    const Spot center = nearestOnBody(boss, feet);
    const double room = boss.shape.elbowRoom;
    const double distance = flatDistance(center, feet);
    if (distance >= room || std::abs(feet.z - center.z) > boss.shape.floor) {
        return;
    }
    const double away = distance > 0.01 ? headingTo(center, feet) : boss.yaw;
    Spot out = moved(center, away, room);
    out.z = feet.z;
    auto to = toUnits(out);
    // Jamais dans un mur, ni sous le relief d'une pente.
    const std::int32_t ground = _movement.groundBelow(to[0], to[1], to[2] + 256);
    const sim::Enclosure* arena = _movement.enclosureAround(state.position);
    const bool outside = arena != nullptr && !arena->covers(to[0], to[1]);
    if (outside || ground == sim::kNoGround || _movement.isSolid(to[0], to[1], to[2] + 64, to[2] + 460)) {
        return;
    }
    to[2] = std::max(to[2], ground);
    state.position = to;
}

void GameWorld::tellHealth(BossLair& lair) {
    const Boss& boss = bodyOf(lair);
    const bool shown = !isAsleep(lair);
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

void GameWorld::tellArena(BossLair& lair) {
    const sim::Enclosure arena = enclosureOf(lair);
    for (net::PlayerId id = 0; id < kMaxPlayers; ++id) {
        const Motion* motion = motionComponentOf(id);
        const bool near = motion && flatDistance(bodyOf(lair).home, toSpot(motion->state.position)) <
                                        kBossSightRadius;
        const bool closed = lair.closed && near;
        if (closed != lair.toldClosed[id] && motion) {
            _outbox[id].push_back(sim::toArenaState(speciesOf(lair), closed, arena));
        }
        lair.toldClosed[id] = closed;
    }
}

void GameWorld::dropSpoils(const BossLair& lair) {
    BagContents contents;
    std::size_t slot = 0;
    for (const SpoilDef& spoil : spoilsOf(lair)) {
        if (const auto item = _catalog.findItem(spoil.item)) {
            contents.slots[slot++] = {item->value, spoil.count};
        }
    }
    const Boss& boss = bodyOf(lair);
    const Spot front = moved(boss.at, boss.yaw, boss.shape.nose + boss.shape.elbowRoom + 1.5);
    (void)_bags.drop(_registry, toUnits(front), contents);
    dropRelicOf(markerOf(lair), front, boss.yaw);
    kLog.info("boss vaincu : {}", markerOf(lair));
}

} // namespace odyssee::server

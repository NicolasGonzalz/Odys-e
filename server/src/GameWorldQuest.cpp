// La trame principale dans le monde (docs/ZONES.md) : artefacts laissés par les boss, mécanismes, étapes du groupe.
#include "GameWorld.hpp"

#include "odyssee/core/Log.hpp"
#include "odyssee/quest/Barriers.hpp"

#include <algorithm>
#include <cmath>
#include <numbers>

namespace odyssee::server {

namespace {

constexpr log::Logger kLog{"trame"};

constexpr double kRelicRing = 2.2;  ///< autour du butin : assez loin du sac pour qu'on le voie
constexpr double kHeadRoom = 1.8;   ///< il faut pouvoir s'y tenir debout

} // namespace

/// Un endroit dégagé près du butin, au sol ; à défaut, sur le butin.
Spot GameWorld::relicSpotNear(const Spot& loot, double awayFromBoss) const {
    for (const double turn : {90.0, -90.0, 0.0, 45.0, -45.0}) {
        Spot spot = moved(loot, awayFromBoss + turn * kDegree, kRelicRing);
        auto at = toUnits(spot);
        const std::int32_t ground = _movement.groundBelow(at[0], at[1], at[2] + 256);
        if (ground == sim::kNoGround || std::abs(ground - at[2]) > 512) {
            continue;
        }
        at[2] = ground;
        if (!_movement.isSolid(at[0], at[1], at[2] + 64, at[2] + static_cast<std::int32_t>(kHeadRoom * 256))) {
            return toSpot(at);
        }
    }
    return loot;
}

void GameWorld::dropRelicOf(std::string_view boss, const Spot& loot, double awayFromBoss) {
    const auto rank = _quest.dropRelic(boss, toUnits(relicSpotNear(loot, awayFromBoss)));
    if (!rank) {
        return;
    }
    kLog.info("{} laisse son artefact", boss);
    tellAll(net::RelicState{*rank, true, _quest.lyingRelics().at(*rank)});
}

void GameWorld::useMechanism(net::PlayerId player, std::uint8_t rank) {
    const Motion* motion = motionComponentOf(player);
    if (!motion || !_quest.isReady(rank, motion->state.position)) {
        return; // le client n'aurait pas dû le proposer
    }
    const quest::Mechanism& mechanism = *quest::mechanismAt(rank);
    if (mechanism.kind == quest::MechanismKind::Ride) {
        departWagon(rank);
        return;
    }
    if (mechanism.kind == quest::MechanismKind::Keypad || !payFor(player, mechanism)) {
        return; // un pavé attend son code (enterCode)
    }
    const auto step = _quest.use(rank, motion->state.position);
    if (mechanism.kind == quest::MechanismKind::Relic) {
        tellAll(net::RelicState{rank, false, {}});
    }
    announceMilestone(player, *step);
}

void GameWorld::enterCode(net::PlayerId player, const net::EnterCode& typed) {
    const Motion* motion = motionComponentOf(player);
    if (!motion || !_quest.isReady(typed.mechanism, motion->state.position)) {
        return;
    }
    if (quest::mechanismAt(typed.mechanism)->code != typed.code) {
        _outbox[player].push_back(net::CodeRefused{typed.mechanism});
        return;
    }
    announceMilestone(player, *_quest.use(typed.mechanism, motion->state.position));
}

/// Prend dans le sac du joueur ce que la réparation demande ; rien n'est pris s'il manque quelque chose.
bool GameWorld::payFor(net::PlayerId player, const quest::Mechanism& mechanism) {
    Inventory* bag = mutableInventoryOf(player);
    std::vector<std::pair<data::ItemId, std::uint32_t>> parts;
    for (const quest::Cost& cost : mechanism.costs) {
        if (cost.count == 0) {
            continue;
        }
        const auto item = _catalog.findItem(cost.item);
        if (!item || bag == nullptr || countItem(*bag, *item) < cost.count) {
            return false;
        }
        parts.emplace_back(*item, cost.count);
    }
    for (const auto& [item, count] : parts) {
        (void)removeItem(*bag, item, count);
    }
    return true;
}

/// Le wagon part avec ceux qui sont dedans.
void GameWorld::departWagon(std::uint8_t rank) {
    const auto gone = [rank](const WagonRide& ride) { return ride.mechanism == rank; };
    const world::Marker* wagon = _quest.markerOf(quest::mechanismAt(rank)->id);
    if (wagon == nullptr || std::ranges::any_of(_rides, gone)) {
        return;
    }
    WagonRide ride{rank, {}};
    for (net::PlayerId id = 0; id < kMaxPlayers; ++id) {
        const Motion* motion = motionComponentOf(id);
        if (motion && isAboard(motion->state.position, *wagon)) {
            ride.riders.push_back(id);
            _outbox[id].push_back(net::RideStarted{rank});
        }
    }
    _rides.push_back(std::move(ride));
}

void GameWorld::stepWagons() {
    for (WagonRide& ride : _rides) {
        if (--ride.ticksLeft == 0) {
            arrive(ride);
        }
    }
    std::erase_if(_rides, [](const WagonRide& ride) { return ride.ticksLeft == 0; });
}

void GameWorld::arrive(const WagonRide& ride) {
    const quest::Mechanism& line = *quest::mechanismAt(ride.mechanism);
    const world::Marker* from = _quest.markerOf(line.id);
    const world::Marker* to = _quest.markerOf(line.leadsTo);
    if (from == nullptr || to == nullptr) {
        return;
    }
    for (const net::PlayerId id : ride.riders) {
        Motion* motion = _players[id] ? _registry.get<Motion>(*_players[id]) : nullptr;
        if (motion == nullptr || !isAboard(motion->state.position, *from)) {
            continue; // parti du jeu, mort, ou descendu avant la fermeture des portes
        }
        motion->state.position = acrossTheLine(motion->state.position, *from, *to);
        motion->state.velocity = {};
    }
}

void GameWorld::setBarriers(std::vector<world::Marker> markers) {
    _barrierMarkers = std::move(markers);
    openPassages();
}

void GameWorld::openPassages() {
    _movement.setBarriers(quest::closedBarriers(_barrierMarkers, _quest.done()));
    _fauna.setCagesOpen(_quest.done().has(quest::Milestone::WallDown));
}

/// Une fabrication de la trame est finie : l'étape est au groupe, rien ne va dans le sac.
void GameWorld::finishQuestCraft(net::PlayerId player, quest::Milestone step) {
    if (_quest.craft(step)) {
        announceMilestone(player, step);
    }
}

void GameWorld::announceMilestone(net::PlayerId player, quest::Milestone step) {
    openPassages();
    kLog.info("{} fait avancer la trame : {}", controlOf(player)->name, quest::keyOf(step));
    tellAll(net::QuestState{_quest.done().bits(), static_cast<std::uint8_t>(step), player});
}

void GameWorld::greetQuest(net::PlayerId player) {
    _outbox[player].push_back(net::QuestState{_quest.done().bits(), net::kNoMilestone, player});
    for (const auto& [rank, at] : _quest.lyingRelics()) {
        _outbox[player].push_back(net::RelicState{rank, true, at});
    }
}

void GameWorld::tellAll(const net::GameEvent& event) {
    for (net::PlayerId id = 0; id < kMaxPlayers; ++id) {
        if (_players[id]) {
            _outbox[id].push_back(event);
        }
    }
}

void GameWorld::startTrialQuest(std::span<const std::string> steps) {
    quest::Milestones done;
    for (const std::string& key : steps) {
        if (const auto step = quest::milestoneFrom(key)) {
            done.add(*step);
        } else {
            const double ahead = static_cast<double>(_spawn.yaw) * 2.0 * std::numbers::pi / 65536.0;
            dropRelicOf(key, toSpot(_spawn.position), ahead - 90.0 * kDegree);
        }
    }
    _quest.restore(done);
    openPassages();
}

void GameWorld::saveQuest(WorldSave& save) const {
    for (std::size_t i = 0; i < quest::kMilestoneCount; ++i) {
        const auto step = static_cast<quest::Milestone>(i);
        if (_quest.done().has(step)) {
            save.milestones.emplace_back(quest::keyOf(step));
        }
    }
    for (const auto& [rank, at] : _quest.lyingRelics()) {
        save.relics.push_back({std::string(quest::mechanismAt(rank)->id), at});
    }
}

/// Les étapes ne dépendent pas de la carte ; un artefact au sol, si (son boss le laissera de nouveau).
void GameWorld::loadQuest(const WorldSave& save, bool sameMap) {
    quest::Milestones done;
    for (const std::string& key : save.milestones) {
        if (const auto step = quest::milestoneFrom(key)) {
            done.add(*step);
        }
    }
    _quest.restore(done);
    openPassages();
    if (!sameMap) {
        return;
    }
    for (const SavedRelic& relic : save.relics) {
        (void)_quest.dropRelic(relic.boss, relic.position);
    }
}

} // namespace odyssee::server

// Les postes des joueurs (docs/GAMEPLAY.md §2) : les poser, les reprendre, ranger dans un coffre,
// dormir dans un sac de couchage.
#include "GameWorld.hpp"

#include "resources/HarvestReach.hpp"

#include "odyssee/core/Log.hpp"

#include <algorithm>
#include <utility>

namespace odyssee::server {

namespace {

constexpr log::Logger kLog{"postes"};

/// Clic droit tenu 1 s devant un poste : on le reprend.
constexpr std::uint32_t kPickUpTicks = kTickRate;
/// Un poste ne se pose pas sur quelqu'un : place laissée autour des autres joueurs (40 cm).
constexpr std::int32_t kBodyRoom = 102;

net::StationNotice notice(data::StationKind kind, net::StationOutcome outcome) {
    return {static_cast<std::uint8_t>(kind), outcome};
}

} // namespace

std::optional<data::StationKind> GameWorld::heldStation(const PlayerControl& control,
                                                        const Inventory& inventory) const {
    const std::size_t slot = control.lastCommand.heldSlot;
    if (slot >= inventory.slots.size() || inventory.slots[slot].count == 0) {
        return std::nullopt;
    }
    const data::ItemDef* item = _catalog.item(data::ItemId{inventory.slots[slot].item});
    return item && item->category == data::ItemCategory::Station ? data::stationKindOf(item->key)
                                                                 : std::nullopt;
}

void GameWorld::buildWith(net::PlayerId player) {
    const ecs::Entity entity = *_players[player];
    const PlayerControl& control = *_registry.get<PlayerControl>(entity);
    Builder& builder = *_registry.get<Builder>(entity);
    if (!control.lastCommand.isPressed(net::InputButton::Secondary)) {
        builder = Builder{};
        return;
    }
    const auto held = heldStation(control, *_registry.get<Inventory>(entity));
    if (held) {
        const auto secondary = static_cast<std::uint16_t>(net::InputButton::Secondary);
        if ((control.pressedThisTick & secondary) != 0) {
            _outbox[player].push_back(notice(*held, placeStation(player, *held)));
        }
        builder.spent = true; // garder le bouton tenu ne reprend pas ce qu'on vient de poser
        return;
    }
    if (!builder.spent && ++builder.heldTicks >= kPickUpTicks) {
        builder.spent = true;
        pickUpStation(player);
    }
}

net::StationOutcome GameWorld::placeStation(net::PlayerId player, data::StationKind kind) {
    const sim::PlayerState& state = motionComponentOf(player)->state;
    const auto spot = data::stationSpotBefore(_movement, state.position, state.yaw, kind,
                                              _stations.placed(_registry));
    if (!spot.fits || isOnSomeone(spot.station, player)) {
        return net::StationOutcome::NoSpot;
    }
    if (!_stations.place(_registry, spot.station)) {
        return net::StationOutcome::TooMany;
    }
    Inventory& inventory = *mutableInventoryOf(player);
    net::InventorySlot& cell = inventory.slots[controlOf(player)->lastCommand.heldSlot];
    cell.count = static_cast<std::uint16_t>(cell.count - 1);
    cell.item = cell.count == 0 ? std::uint16_t{0} : cell.item;
    inventory.changed = true;
    refreshObstacles(); // un autre joueur peut poser dans le même tick
    kLog.info("{} pose : {}", controlOf(player)->name, data::stationItemKey(kind));
    return net::StationOutcome::Placed;
}

bool GameWorld::isOnSomeone(const data::PlacedStation& station, net::PlayerId builder) const {
    const data::StationSize size = data::stationSize(station.kind);
    const std::int64_t room = std::int64_t{size.halfWidth} + kBodyRoom;
    for (net::PlayerId id = 0; id < kMaxPlayers; ++id) {
        const Motion* motion = id != builder ? motionComponentOf(id) : nullptr;
        if (motion && size.solid &&
            horizontalDistanceSquared(motion->state.position, station.position) < room * room) {
            return true;
        }
    }
    return false;
}

void GameWorld::pickUpStation(net::PlayerId player) {
    const sim::PlayerState& state = motionComponentOf(player)->state;
    const auto target = _stations.aimedAt(_registry, state.position, state.yaw);
    if (!target) {
        return;
    }
    const data::StationKind kind = _registry.get<Station>(*target)->kind;
    const auto item = _catalog.findItem(data::stationItemKey(kind));
    const ChestSlots* chest = _registry.get<ChestSlots>(*target);
    if (chest && !chest->empty()) {
        _outbox[player].push_back(notice(kind, net::StationOutcome::NotEmpty));
        return;
    }
    if (!item || giveItem(player, *item, 1) != 0) {
        _outbox[player].push_back(notice(kind, net::StationOutcome::BagFull));
        return;
    }
    if (kind == data::StationKind::SleepingBag) {
        forgetRestAt(_registry.get<Placement>(*target)->position);
    }
    _stations.remove(_registry, *target);
    _outbox[player].push_back(notice(kind, net::StationOutcome::PickedUp));
}

void GameWorld::useStation(net::PlayerId player, net::EntityId id) {
    closeChest(player);
    const auto target = _stations.within(_registry, id, motionComponentOf(player)->state.position);
    if (!target) {
        return;
    }
    if (_registry.get<ChestSlots>(*target)) {
        _openChests[player] = id;
        sendChest(player);
    } else if (_registry.get<Station>(*target)->kind == data::StationKind::SleepingBag) {
        const sim::PlayerState& state = motionComponentOf(player)->state;
        *_registry.get<RestPoint>(*_players[player]) = RestPoint{state.position, state.yaw};
        _outbox[player].push_back(
            notice(data::StationKind::SleepingBag, net::StationOutcome::RestSet));
    }
}

void GameWorld::forgetRestAt(const std::array<std::int32_t, 3>& bag) {
    constexpr std::int64_t kReach = StationField::kReach;
    const RestPoint home{_spawn.position, _spawn.yaw};
    const auto forget = [&](RestPoint& rest) {
        if (horizontalDistanceSquared(rest.position, bag) <= kReach * kReach) {
            rest = home;
        }
    };
    _registry.each<RestPoint>([&](ecs::Entity, RestPoint& rest) { forget(rest); });
    for (auto& [name, player] : _absent) {
        forget(player.rest);
    }
}

ChestSlots* GameWorld::openChestOf(net::PlayerId player) {
    if (!_openChests[player] || !motionComponentOf(player)) {
        return nullptr;
    }
    const auto chest = _stations.within(_registry, *_openChests[player],
                                        motionComponentOf(player)->state.position);
    return chest ? _registry.get<ChestSlots>(*chest) : nullptr;
}

void GameWorld::moveChestItem(net::PlayerId player, const net::MoveChestItem& move) {
    Inventory* inventory = mutableInventoryOf(player);
    ChestSlots* chest = openChestOf(player);
    const std::size_t bag = inventory ? inventory->slots.size() : 0;
    if (!inventory || !chest || std::max(move.from, move.to) >= bag + chest->slots.size()) {
        return;
    }
    const auto cell = [&](std::size_t index) -> net::InventorySlot& {
        return index < bag ? inventory->slots[index] : chest->slots[index - bag];
    };
    if (move.from == move.to || !moveSlot(cell(move.from), cell(move.to), _catalog)) {
        return;
    }
    inventory->changed = true;
    for (net::PlayerId viewer = 0; viewer < kMaxPlayers; ++viewer) {
        if (_openChests[viewer] == _openChests[player]) {
            sendChest(viewer);
        }
    }
}

void GameWorld::sendChest(net::PlayerId player) {
    if (const ChestSlots* chest = openChestOf(player)) {
        _outbox[player].push_back(net::ChestContents{*_openChests[player], chest->slots});
    }
}

void GameWorld::closeChest(net::PlayerId player) {
    if (std::exchange(_openChests[player], std::nullopt)) {
        _outbox[player].push_back(net::ChestContents{});
    }
}

void GameWorld::stepStations() {
    for (net::PlayerId player = 0; player < kMaxPlayers; ++player) {
        if (!_players[player]) {
            continue;
        }
        buildWith(player);
        if (_openChests[player] && !openChestOf(player)) {
            closeChest(player); // trop loin, ou coffre repris par quelqu'un
        }
    }
}

bool GameWorld::isNearStation(net::PlayerId player, data::Station station) const {
    const auto kind = data::stationKindFor(station);
    const Motion* motion = motionComponentOf(player);
    return !kind || (motion && _stations.isNear(_registry, motion->state.position, *kind));
}

void GameWorld::saveStations(WorldSave& save) const {
    for (const ecs::Entity entity : _stations.stations()) {
        const Station* station = _registry.get<Station>(entity);
        const Placement* placement = _registry.get<Placement>(entity);
        if (!station || !placement || station->fixed) {
            continue;
        }
        const ChestSlots* chest = _registry.get<ChestSlots>(entity);
        save.stations.push_back({{station->kind, placement->position, placement->yaw},
                                 chest ? chest->slots : std::vector<net::InventorySlot>{}});
    }
}

void GameWorld::loadStations(const std::vector<SavedStation>& saved) {
    for (const SavedStation& station : saved) {
        const auto entity = _stations.place(_registry, station.where);
        ChestSlots* chest = entity ? _registry.get<ChestSlots>(*entity) : nullptr;
        if (chest) {
            const std::size_t count = std::min(chest->slots.size(), station.slots.size());
            std::copy_n(station.slots.begin(), count, chest->slots.begin());
        }
    }
}

} // namespace odyssee::server

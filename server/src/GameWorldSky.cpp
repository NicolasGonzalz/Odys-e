// Le ciel et l'air (docs/GAMEPLAY.md § 8) : heure, météo, froid, gaz toxique, masque, sommeil.
#include "GameWorld.hpp"

#include "resources/HarvestReach.hpp"

#include "odyssee/core/Log.hpp"

#include <algorithm>
#include <cstdlib>

namespace odyssee::server {

namespace {

constexpr log::Logger kLog{"ciel"};

constexpr std::uint32_t kResyncTicks = 60 * kTickRate; ///< tout le monde à la même heure
constexpr std::int64_t kFireReach = 5 * 256;
constexpr std::int64_t kBedReach = 256; ///< se lever, c'est s'éloigner d'un mètre
constexpr std::int32_t kNightHunger = VitalsTuning::kVitalScale / 5; ///< dormir creuse
constexpr std::int32_t kAfterNight = VitalsTuning::kVitalScale / 10; ///< sans jamais affamer

std::int32_t afterNight(std::int32_t need) {
    return std::min(need, std::max(kAfterNight, need - kNightHunger));
}

} // namespace

void GameWorld::stepSky() {
    const net::Weather before = _sky.weather;
    _sky = server::stepSky(_sky);
    if (_sky.weather != before || _sky.clock.tick % kResyncTicks == 0) {
        tellSky(false);
    }
}

void GameWorld::tellSky(bool leap) {
    for (net::PlayerId id = 0; id < kMaxPlayers; ++id) {
        if (_players[id]) {
            _outbox[id].push_back(toWorldSky(_sky, leap));
        }
    }
}

void GameWorld::stepExposure() {
    _registry.each<PlayerControl, Motion, Vitals>(
        [this](ecs::Entity entity, const PlayerControl& control, const Motion& motion, Vitals& vitals) {
            Exposure& exposure = *_registry.get<Exposure>(entity);
            Inventory& inventory = *_registry.get<Inventory>(entity);
            if ((control.pressedThisTick & static_cast<std::uint16_t>(net::InputButton::Mask)) != 0) {
                toggleMask(exposure.mask, inventory, _catalog);
            }
            const Air air = airAt(_movement, _climate, _sky, motion.state.position);
            exposure.breathed = breatheThrough(exposure.mask, inventory, _catalog, air.gas);
            exposure.sheltered = air.sheltered;
            const Comfort comfort{clothesWarmth(inventory, _catalog), isByFire(motion.state.position),
                                  isSoaked(air, motion.state.position)};
            exposure.felt = feltTemperature(air, comfort);
            vitals = stepWarmth(vitals, exposure.felt, comfort.byFire);
            vitals = stepToxin(vitals, exposure.breathed);
        });
}

bool GameWorld::isByFire(const std::array<std::int32_t, 3>& feet) const {
    return std::ranges::any_of(_stations.placed(_registry), [&](const data::PlacedStation& station) {
        const bool burns = station.kind == data::StationKind::Campfire ||
                           station.kind == data::StationKind::Forge;
        return burns && horizontalDistanceSquared(station.position, feet) <= kFireReach * kFireReach &&
               std::abs(station.position[2] - feet[2]) <= kFireReach;
    });
}

/// Couché dans son sac, la nuit : quand tous les joueurs présents dorment, c'est le matin.
net::StationOutcome GameWorld::lieDown(net::PlayerId player) {
    if (!_sky.clock.isNight()) {
        return net::StationOutcome::RestSet;
    }
    _beds[player] = motionComponentOf(player)->state.position;
    for (net::PlayerId id = 0; id < kMaxPlayers; ++id) {
        if (_players[id] && !isInBed(id)) {
            return net::StationOutcome::Waiting;
        }
    }
    wakeUpAtDawn();
    return net::StationOutcome::Slept;
}

bool GameWorld::isInBed(net::PlayerId player) const {
    const Motion* motion = motionComponentOf(player);
    return motion && _beds[player] &&
           horizontalDistanceSquared(motion->state.position, *_beds[player]) <= kBedReach * kBedReach;
}

void GameWorld::wakeUpAtDawn() {
    _sky.clock = sim::nextDawn(_sky.clock);
    _beds.fill(std::nullopt);
    _registry.each<PlayerControl, Vitals>([](ecs::Entity, const PlayerControl&, Vitals& vitals) {
        vitals.hunger = afterNight(vitals.hunger);
        vitals.thirst = afterNight(vitals.thirst);
    });
    tellSky(true);
    kLog.info("tout le monde a dormi : jour {}", _sky.clock.day);
}

std::optional<Exposure> GameWorld::exposureOf(net::PlayerId player) const {
    if (player >= kMaxPlayers || !_players[player]) {
        return std::nullopt;
    }
    const Exposure* exposure = _registry.get<Exposure>(*_players[player]);
    return exposure ? std::optional(*exposure) : std::nullopt;
}

net::OwnVitals GameWorld::ownVitalsOf(net::PlayerId player) const {
    const auto vitals = vitalsOf(player);
    const auto exposure = exposureOf(player);
    if (!vitals || !exposure) {
        return {};
    }
    net::OwnVitals shown = toOwnVitals(*vitals);
    shown.filter = toPercent(exposure->mask.filter);
    shown.gas = static_cast<std::uint8_t>(std::clamp(exposure->breathed, 0, 100));
    shown.temperature = static_cast<std::int8_t>(std::clamp(exposure->felt, -90, 90));
    shown.masked = exposure->mask.worn;
    shown.sheltered = exposure->sheltered;
    return shown;
}

} // namespace odyssee::server

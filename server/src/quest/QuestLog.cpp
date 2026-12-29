#include "quest/QuestLog.hpp"

namespace odyssee::server {

void QuestLog::setPlaces(std::span<const world::Marker> markers) {
    for (const world::Marker& marker : markers) {
        if (const auto rank = quest::mechanismOf(marker.id)) {
            _switches[*rank] = marker;
        }
    }
}

std::optional<std::uint8_t> QuestLog::dropRelic(std::string_view boss, const Position& at) {
    const auto rank = quest::mechanismOf(boss);
    const quest::Mechanism* relic = rank ? quest::mechanismAt(*rank) : nullptr;
    if (relic == nullptr || relic->kind != quest::MechanismKind::Relic || _done.has(relic->grants)) {
        return std::nullopt;
    }
    _relics[*rank] = at;
    return rank;
}

std::optional<quest::Milestone> QuestLog::use(std::uint8_t rank, const Position& feet) {
    const quest::Mechanism* mechanism = quest::mechanismAt(rank);
    if (!isReady(rank, feet) || mechanism->kind == quest::MechanismKind::Ride) {
        return std::nullopt;
    }
    _done.add(mechanism->grants);
    _relics.erase(rank);
    return mechanism->grants;
}

bool QuestLog::isReady(std::uint8_t rank, const Position& feet) const {
    const quest::Mechanism* mechanism = quest::mechanismAt(rank);
    const auto place = placeOf(rank);
    if (mechanism == nullptr || !place || !quest::isWithinUse(feet, *place) || !_done.hasAll(mechanism->needs)) {
        return false;
    }
    return mechanism->kind == quest::MechanismKind::Ride || !_done.has(mechanism->grants);
}

const world::Marker* QuestLog::markerOf(std::string_view id) const {
    const auto rank = quest::mechanismOf(id);
    const auto found = rank ? _switches.find(*rank) : _switches.end();
    return found == _switches.end() ? nullptr : &found->second;
}

bool QuestLog::canCraft(quest::Milestone step) const {
    return !_done.has(step) && _done.hasAll(quest::needsOf(step));
}

bool QuestLog::craft(quest::Milestone step) {
    if (!canCraft(step)) {
        return false;
    }
    _done.add(step);
    return true;
}

std::optional<QuestLog::Position> QuestLog::placeOf(std::uint8_t rank) const {
    if (const auto lying = _relics.find(rank); lying != _relics.end()) {
        return lying->second;
    }
    if (const auto fixed = _switches.find(rank); fixed != _switches.end()) {
        return fixed->second.position;
    }
    return std::nullopt;
}

} // namespace odyssee::server

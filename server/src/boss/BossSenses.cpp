#include "boss/BossSenses.hpp"

#include "boss/Sight.hpp"

#include <algorithm>
#include <cmath>
#include <cstddef>
#include <vector>

namespace odyssee::server {

namespace {

std::optional<net::PlayerId> chooseTarget(Boss& boss, std::span<const Fighter> fighters,
                                          const sim::Terrain& terrain) {
    std::vector<net::PlayerId> seen;
    std::vector<double> weights;
    for (const Fighter& fighter : fighters) {
        if (canSee(boss, fighter, terrain)) {
            seen.push_back(fighter.id);
            weights.push_back(1.0 / (5.0 + flatDistance(boss.at, fighter.feet)));
        }
    }
    if (seen.empty()) {
        return std::nullopt;
    }
    std::discrete_distribution<std::size_t> pick(weights.begin(), weights.end());
    return seen[pick(boss.dice)];
}

} // namespace

const Fighter* find(std::span<const Fighter> fighters, std::optional<net::PlayerId> id) {
    const auto found = std::ranges::find_if(fighters, [&](const Fighter& f) { return f.id == id; });
    return found == fighters.end() ? nullptr : &*found;
}

void watchTarget(Boss& boss, std::span<const Fighter> fighters, const sim::Terrain& terrain) {
    const Fighter* target = find(fighters, boss.target);
    if (target != nullptr && canSee(boss, *target, terrain)) {
        boss.lastSeen = target->feet;
        boss.unseenTicks = 0;
        return;
    }
    ++boss.unseenTicks;
}

void lookForTarget(Boss& boss, std::span<const Fighter> fighters, const sim::Terrain& terrain) {
    if (const auto seen = chooseTarget(boss, fighters, terrain)) {
        boss.target = seen;
        watchTarget(boss, fighters, terrain);
    }
}

bool isDisturbed(const Boss& boss, std::span<const Fighter> fighters, double wakeDistance) {
    return boss.disturbed || std::ranges::any_of(fighters, [&](const Fighter& fighter) {
        return flatDistance(boss.at, fighter.feet) < wakeDistance &&
               std::abs(fighter.feet.z - boss.at.z) < boss.shape.floor;
    });
}

bool isAlone(const Boss& boss, std::span<const Fighter> fighters, double radius) {
    return std::ranges::none_of(fighters, [&](const Fighter& fighter) {
        return flatDistance(boss.home, fighter.feet) < radius;
    });
}

} // namespace odyssee::server

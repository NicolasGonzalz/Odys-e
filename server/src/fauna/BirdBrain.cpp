#include "fauna/AnimalBrain.hpp"
#include "fauna/AnimalMotion.hpp"
#include "fauna/AnimalSenses.hpp"

#include <algorithm>
#include <cmath>
#include <numbers>

namespace odyssee::server {

namespace {

constexpr double kGlideOdds = 0.5;
constexpr double kReached = 5.0;
constexpr double kSoars = 20.0; ///< vol plus haut que ça : c'est un planeur, il reste longtemps en l'air
constexpr double kGravity = 9.8;

double height(const Animal& bird) {
    return bird.kind->flight->heightCm / 100.0;
}

/// Un point du ciel au-dessus de son territoire.
void chooseSky(Animal& bird, const Surroundings& around) {
    const double heading = around.draw(-std::numbers::pi, std::numbers::pi);
    bird.goal = moved(bird.home, heading, bird.roam() * around.draw(0.4, 1.2));
    bird.goal.z = bird.home.z + height(bird) * around.draw(0.6, 1.2);
}

void takeOff(Animal& bird, const Surroundings& around) {
    chooseSky(bird, around);
    bird.scaredTicks = ticksOf(height(bird) > kSoars ? around.draw(35.0, 80.0) : around.draw(9.0, 22.0));
    bird.play(AnimalMove::TakeOff, bird.kind->flight->takeOffMs / 1000.0);
}

/// Au sol : il picore, sautille, et s'envole si on approche.
void feed(Animal& bird, const Surroundings& around) {
    const bool alarmed = bird.scaredTicks > 0 || (isLookingUp(bird) && noticed(bird, around) != nullptr);
    if (alarmed || (bird.done() && around.chance(0.08))) {
        takeOff(bird, around);
        return;
    }
    strollAbout(bird, around);
}

void rise(Animal& bird, const Surroundings& around) {
    if (bird.ticks > ticksOf(0.2)) {
        flyToward(bird, bird.goal, bird.pace(2) * 0.5, around.terrain);
    }
    if (bird.done()) {
        bird.play(AnimalMove::Fly, around.draw(2.0, 4.0));
    }
}

bool isQuiet(const Animal& bird, const Spot& spot, const Surroundings& around) {
    return std::ranges::none_of(around.fighters, [&](const Fighter& fighter) {
        return flatDistance(spot, fighter.feet) < bird.sight() * 1.3;
    });
}

/// Descend vers un coin sec et tranquille de son territoire ; aucun : il tourne encore un peu.
void seekGround(Animal& bird, const Surroundings& around) {
    chooseSky(bird, around);
    Spot down = bird.goal;
    const auto at = toUnits(down);
    down.z = around.terrain.groundHeight(at[0], at[1]) / static_cast<double>(net::kPositionUnitsPerMeter);
    if (down.z > 0.2 && isQuiet(bird, down, around)) {
        bird.goal = down;
        bird.boldTicks = 1; // il vise le sol
        return;
    }
    bird.scaredTicks = ticksOf(6.0);
}

void beat(Animal& bird, const Surroundings& around) {
    const bool gliding = bird.move == AnimalMove::Glide;
    flyToward(bird, bird.goal, bird.pace(gliding ? 1 : 2), around.terrain);
    if (bird.done()) {
        const bool glide = around.chance(height(bird) > kSoars ? 0.85 : kGlideOdds);
        bird.play(glide ? AnimalMove::Glide : AnimalMove::Fly, around.draw(1.5, 4.5));
    }
    const double left = flatDistance(bird.at, bird.goal);
    if (bird.boldTicks == 0 && bird.scaredTicks > 0) {
        --bird.scaredTicks;
        if (left < kReached) {
            chooseSky(bird, around);
        }
        return;
    }
    if (bird.boldTicks == 0) {
        seekGround(bird, around);
    } else if (left < kReached && bird.at.z - bird.goal.z < 3.5) {
        bird.play(AnimalMove::Land, bird.kind->flight->landingMs / 1000.0);
    } else if (left < kReached) {
        bird.goal = moved(bird.goal, bird.yaw, 0.0); // trop haut : il spirale au-dessus du point
    }
}

void land(Animal& bird, const Surroundings& around) {
    const double left = 1.0 - std::min(1.0, static_cast<double>(bird.ticks) / bird.lasts);
    bird.at = moved(bird.at, bird.yaw, bird.pace(1) * 0.35 * left / kTickRate);
    const double floor = groundUnder(bird.at, around.terrain);
    const auto remaining = static_cast<double>(std::max(1U, bird.lasts - std::min(bird.lasts - 1U, bird.ticks)));
    bird.at.z += (floor - bird.at.z) / std::max(1.0, remaining * 0.7);
    if (bird.done()) {
        bird.at.z = floor;
        bird.boldTicks = 0;
        bird.scaredTicks = 0;
        bird.play(AnimalMove::Idle, around.draw(1.0, 3.0));
    }
}

} // namespace

void thinkBird(Animal& bird, const Surroundings& around) {
    switch (bird.move) {
    case AnimalMove::TakeOff:
        return rise(bird, around);
    case AnimalMove::Fly:
    case AnimalMove::Glide:
        return beat(bird, around);
    case AnimalMove::Land:
        return land(bird, around);
    default:
        return feed(bird, around);
    }
}

void fallDown(Animal& bird, const sim::Terrain& terrain) {
    ++bird.ticks;
    bird.fallSpeed += kGravity / kTickRate;
    bird.at.z -= bird.fallSpeed / kTickRate;
    const auto at = toUnits(bird.at);
    const double floor = terrain.groundHeight(at[0], at[1]) / static_cast<double>(net::kPositionUnitsPerMeter);
    if (bird.at.z <= floor) {
        bird.at.z = floor;
        bird.play(AnimalMove::Dead);
    }
}

} // namespace odyssee::server

#include "fauna/AnimalBrain.hpp"
#include "fauna/AnimalMotion.hpp"
#include "fauna/AnimalSenses.hpp"

#include <algorithm>

namespace odyssee::server {

namespace {

constexpr double kFleeSeconds = 6.0;
constexpr double kStillSeconds = 2.2;  ///< figé, il espère ne pas avoir été vu
constexpr double kTooClose = 0.55;     ///< part de sa vue : là, il détale
constexpr double kZigzagSeconds = 0.7;

void startle(Animal& animal, const Fighter& threat) {
    animal.goal = threat.feet;
    animal.scaredTicks = ticksOf(kFleeSeconds);
}

void watch(Animal& animal, const Fighter& threat) {
    if (animal.move != AnimalMove::Alert) {
        animal.play(AnimalMove::Alert, kStillSeconds);
    }
    turnAnimal(animal, headingTo(animal.at, threat.feet), 90.0);
    const double distance = flatDistance(animal.at, threat.feet);
    if (distance < animal.sight() * kTooClose || (animal.done() && !threat.crouched)) {
        startle(animal, threat);
    }
}

} // namespace

void fleeFromGoal(Animal& animal, const Surroundings& around) {
    if (animal.move != AnimalMove::Run) {
        animal.play(AnimalMove::Run);
    }
    // Les petits crochètent : un coup à droite, un coup à gauche.
    const bool small = animal.kind->bodyHeightCm < 60;
    const bool left = (animal.ticks / ticksOf(kZigzagSeconds)) % 2 == 0;
    const double zigzag = small ? (left ? 35.0 : -35.0) * kDegree : 0.0;
    const double away = headingTo(animal.goal, animal.at) + zigzag;
    if (!walkToward(animal, away, animal.pace(2), around.terrain)) {
        animal.goal = moved(animal.at, animal.yaw, 3.0); // acculé : il repart d'où il vient
    }
}

void thinkTimid(Animal& animal, const Surroundings& around) {
    const Fighter* threat = isLookingUp(animal) || animal.move == AnimalMove::Alert
                                ? noticed(animal, around)
                                : nullptr;
    if (animal.scaredTicks > 0) {
        --animal.scaredTicks;
        if (threat != nullptr) {
            startle(animal, *threat); // toujours là : il ne s'arrête pas
        }
        fleeFromGoal(animal, around);
        return;
    }
    if (threat != nullptr) {
        watch(animal, *threat);
        return;
    }
    if (animal.move == AnimalMove::Alert && !animal.done()) {
        return; // il écoute encore un peu
    }
    strollAbout(animal, around);
}

} // namespace odyssee::server

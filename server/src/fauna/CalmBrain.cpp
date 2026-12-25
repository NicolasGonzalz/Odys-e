#include "fauna/AnimalBrain.hpp"
#include "fauna/AnimalMotion.hpp"

#include <cmath>
#include <numbers>

namespace odyssee::server {

namespace {

constexpr double kArrived = 1.0;
constexpr double kLongestWalk = 25.0; ///< secondes
constexpr double kHurtSeconds = 0.5;

/// Un point sec de son territoire où aller flâner.
void chooseWalk(Animal& animal, const Surroundings& around) {
    const bool strayed = flatDistance(animal.at, animal.home) > animal.roam();
    const double heading = around.draw(-std::numbers::pi, std::numbers::pi);
    const double distance = animal.roam() * std::sqrt(around.draw(0.0, 1.0)) * (strayed ? 0.4 : 0.9);
    animal.goal = moved(animal.home, heading, distance);
    animal.play(strayed ? AnimalMove::Trot : AnimalMove::Walk, kLongestWalk);
}

void chooseNext(Animal& animal, const Surroundings& around) {
    const double drawn = around.draw(0.0, 1.0);
    const bool strayed = flatDistance(animal.at, animal.home) > animal.roam();
    if (strayed || drawn < 0.35) {
        chooseWalk(animal, around);
    } else if (drawn < 0.72) {
        animal.play(AnimalMove::Graze, around.draw(5.0, 13.0));
    } else {
        animal.play(AnimalMove::Idle, around.draw(3.0, 9.0));
    }
}

bool isWalking(const Animal& animal) {
    return animal.move == AnimalMove::Walk || animal.move == AnimalMove::Trot;
}

} // namespace

bool isCalm(const Animal& animal) {
    return animal.move == AnimalMove::Idle || animal.move == AnimalMove::Graze || isWalking(animal);
}

void strollAbout(Animal& animal, const Surroundings& around) {
    if (!isCalm(animal)) {
        animal.play(AnimalMove::Idle, around.draw(1.0, 3.0));
    }
    if (isWalking(animal)) {
        const double speed = animal.pace(animal.move == AnimalMove::Trot ? 1 : 0);
        const bool moving = walkToward(animal, headingTo(animal.at, animal.goal), speed, around.terrain);
        if (!moving || flatDistance(animal.at, animal.goal) < kArrived) {
            animal.play(AnimalMove::Idle, around.draw(2.0, 6.0));
        }
    }
    if (animal.done()) {
        chooseNext(animal, around);
    }
}

std::optional<Blow> thinkAnimal(Animal& animal, const Surroundings& around) {
    ++animal.ticks;
    if (animal.move == AnimalMove::Hurt && animal.ticks < ticksOf(kHurtSeconds) * 0.6) {
        return std::nullopt; // le sursaut, puis il réagit
    }
    switch (animal.kind->temper) {
    case data::Temper::Timid:
        thinkTimid(animal, around);
        return std::nullopt;
    case data::Temper::Bird:
        thinkBird(animal, around);
        return std::nullopt;
    case data::Temper::Fierce:
    case data::Temper::Hunter:
        return thinkFighter(animal, around);
    }
    return std::nullopt;
}

void provoke(Animal& animal, const Spot& from, std::optional<net::PlayerId> by) {
    constexpr double kFleeSeconds = 9.0;
    const bool fights = animal.kind->attack.has_value();
    if (fights) {
        animal.target = by;
        return;
    }
    animal.goal = from;
    animal.scaredTicks = ticksOf(kFleeSeconds);
}

} // namespace odyssee::server

// Ceux qui se battent : le sanglier, qui prévient puis charge, et les meutes, qui chassent.
#include "fauna/AnimalBrain.hpp"
#include "fauna/AnimalMotion.hpp"
#include "fauna/AnimalSenses.hpp"

#include <cmath>

namespace odyssee::server {

namespace {

constexpr double kGiveUpBeyondRoam = 45.0; ///< mètres au-delà de son territoire
constexpr double kHowlSeconds = 4.4;
constexpr double kHowlOdds = 0.3;
constexpr double kCircle = 9.0;      ///< d'où la meute menace avant de bondir
constexpr double kFierceLeaves = 9.0; ///< le sanglier laisse passer au-delà
constexpr double kFierceCharges = 5.0;
constexpr double kRetreatSeconds = 1.4;
constexpr double kFacing = 35.0 * kDegree;
constexpr double kBlowHeight = 1.8;
constexpr double kPushSpeed = 3.0;

bool isHunter(const Animal& animal) {
    return animal.kind->temper == data::Temper::Hunter;
}

bool isBeaten(const Animal& animal) {
    return isHunter(animal) && animal.health * 4 < animal.kind->health;
}

/// Abandonne : la proie est partie, trop loin de son territoire, ou il est trop blessé.
bool givesUp(const Animal& animal, const Fighter* prey) {
    if (prey == nullptr) {
        return true;
    }
    const double lost = animal.sight() * 2.0;
    return flatDistance(animal.at, prey->feet) > lost ||
           flatDistance(animal.at, animal.home) > animal.roam() + kGiveUpBeyondRoam;
}

void notice(Animal& animal, const Fighter& prey, const Surroundings& around) {
    animal.target = prey.id;
    animal.boldTicks = 0;
    const double distance = flatDistance(animal.at, prey.feet);
    if (isHunter(animal) && animal.kind->model.starts_with("loup") && distance > kCircle * 1.5 &&
        around.chance(kHowlOdds)) {
        animal.play(AnimalMove::Howl, kHowlSeconds);
    }
}

/// Le coup, à l'instant où il porte, si la proie est encore devant et à portée.
std::optional<Blow> strikeAt(const Animal& animal, const Fighter& prey) {
    const data::CreatureAttack& attack = *animal.kind->attack;
    if (animal.ticks != ticksOf(attack.momentMs / 1000.0)) {
        return std::nullopt;
    }
    const double heading = headingTo(animal.at, prey.feet);
    const bool reached = flatDistance(animal.at, prey.feet) < attack.reachCm / 100.0 + 0.4 &&
                         std::abs(turnBetween(animal.yaw, heading)) < kFacing * 1.6 &&
                         std::abs(animal.at.z - prey.feet.z) < kBlowHeight;
    if (!reached) {
        return std::nullopt;
    }
    return Blow{prey.id, attack.damage, heading, kPushSpeed, 1.2};
}

std::optional<Blow> attack(Animal& animal, const Fighter& prey, const Surroundings& around) {
    const data::CreatureAttack& blow = *animal.kind->attack;
    if (animal.ticks < ticksOf(blow.momentMs / 1000.0)) {
        turnAnimal(animal, headingTo(animal.at, prey.feet), 200.0);
    }
    const auto struck = strikeAt(animal, prey);
    if (animal.done()) { // il se dégage avant de revenir
        animal.goal = prey.feet;
        animal.scaredTicks = ticksOf(kRetreatSeconds * around.draw(0.7, 1.4));
    }
    return struck;
}

void charge(Animal& animal, const Fighter& prey, const Surroundings& around) {
    if (animal.move != AnimalMove::Run) {
        animal.play(AnimalMove::Run);
    }
    const double heading = headingTo(animal.at, prey.feet);
    const double reach = animal.kind->attack->reachCm / 100.0;
    const bool facing = std::abs(turnBetween(animal.yaw, heading)) < kFacing;
    if (flatDistance(animal.at, prey.feet) < reach && facing) {
        animal.play(AnimalMove::Attack, animal.kind->attack->lengthMs / 1000.0);
        return;
    }
    if (!walkToward(animal, heading, animal.pace(2) * 0.85, around.terrain)) {
        animal.play(AnimalMove::Threat, 1.0); // hors d'atteinte : il attend en grondant
    }
}

void threaten(Animal& animal, const Fighter& prey, double seconds) {
    if (animal.move != AnimalMove::Threat) {
        animal.play(AnimalMove::Threat, seconds);
    }
    turnAnimal(animal, headingTo(animal.at, prey.feet), 160.0);
}

/// Le sanglier : immobile et grondant tant qu'on garde ses distances ; il charge si on insiste.
void standGround(Animal& animal, const Fighter& prey, const Surroundings& around) {
    const double distance = flatDistance(animal.at, prey.feet);
    const bool angry = animal.health < animal.kind->health;
    if (!angry && distance > kFierceLeaves) {
        if (animal.move != AnimalMove::Alert) {
            animal.play(AnimalMove::Alert, 1.0);
        }
        turnAnimal(animal, headingTo(animal.at, prey.feet), 90.0);
        return;
    }
    const bool patient = animal.move != AnimalMove::Run && !(animal.move == AnimalMove::Threat && animal.done());
    if (!angry && distance > kFierceCharges && patient) {
        threaten(animal, prey, 2.5);
        return;
    }
    charge(animal, prey, around);
}

/// La meute : elle approche au trot, gronde en cercle, puis bondit, chacun à son tour.
void hunt(Animal& animal, const Fighter& prey, const Surroundings& around) {
    const double distance = flatDistance(animal.at, prey.feet);
    if (animal.move == AnimalMove::Run || (animal.move == AnimalMove::Threat && animal.done())) {
        charge(animal, prey, around);
        return;
    }
    if (distance > kCircle && animal.move != AnimalMove::Threat) {
        const bool far = distance > kCircle * 2.0;
        const AnimalMove gait = far ? AnimalMove::Run : AnimalMove::Trot;
        if (gait == AnimalMove::Run) {
            charge(animal, prey, around);
            return;
        }
        if (animal.move != gait) {
            animal.play(gait);
        }
        (void)walkToward(animal, headingTo(animal.at, prey.feet), animal.pace(1), around.terrain);
        return;
    }
    threaten(animal, prey, around.draw(0.5, 2.4));
}

} // namespace

std::optional<Blow> thinkFighter(Animal& animal, const Surroundings& around) {
    if (animal.scaredTicks > 0) { // il se dégage, ou il s'enfuit
        --animal.scaredTicks;
        fleeFromGoal(animal, around);
        return std::nullopt;
    }
    if (animal.move == AnimalMove::Howl && !animal.done()) {
        return std::nullopt;
    }
    if (!animal.target && isLookingUp(animal)) {
        if (const Fighter* seen = noticed(animal, around)) {
            notice(animal, *seen, around);
        }
    }
    if (!animal.target) {
        strollAbout(animal, around);
        return std::nullopt;
    }
    ++animal.boldTicks;
    const Fighter* prey = around.find(animal.target);
    if (givesUp(animal, prey) || isBeaten(animal)) {
        animal.goal = prey != nullptr ? prey->feet : animal.goal;
        animal.scaredTicks = isBeaten(animal) ? ticksOf(12.0) : 0;
        animal.target.reset();
        return std::nullopt;
    }
    if (animal.move == AnimalMove::Attack) {
        return attack(animal, *prey, around);
    }
    if (isHunter(animal)) {
        hunt(animal, *prey, around);
    } else if (flatDistance(animal.at, prey->feet) > animal.sight() * 1.2 &&
               animal.health == animal.kind->health) {
        animal.target.reset(); // on l'a laissé tranquille
    } else {
        standGround(animal, *prey, around);
    }
    return std::nullopt;
}

} // namespace odyssee::server

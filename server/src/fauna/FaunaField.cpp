#include "fauna/FaunaField.hpp"

#include "fauna/AnimalBrain.hpp"
#include "fauna/AnimalMotion.hpp"

#include <algorithm>
#include <limits>
#include <numbers>
#include <utility>

namespace odyssee::server {

namespace {

constexpr double kShotFrightens = 75.0;
constexpr double kShotAttracts = 55.0;
constexpr double kHerdSpread = 7.0; ///< à l'éveil, ils sont groupés
constexpr double kHurtSeconds = 0.5;
constexpr int kSpotTries = 12;

double nearestFighter(const Spot& spot, std::span<const Fighter> fighters) {
    double least = std::numeric_limits<double>::max();
    for (const Fighter& fighter : fighters) {
        least = std::min(least, flatDistance(spot, fighter.feet));
    }
    return least;
}

/// Ce qu'un animal fait quand on ne l'a pas encore vu : un peu de tout.
AnimalMove firstMove(std::minstd_rand& dice) {
    return std::uniform_int_distribution<int>(0, 1)(dice) == 0 ? AnimalMove::Idle : AnimalMove::Graze;
}

void remember(Animal& animal) {
    std::ranges::copy_backward(animal.trail.begin(), animal.trail.end() - 1, animal.trail.end());
    animal.trail.front() = animal.at;
}

bool isGone(const Animal& animal) {
    return animal.move == AnimalMove::Dead && animal.ticks > FaunaField::kCarcassTicks;
}

} // namespace

std::size_t FaunaField::populate(data::CreatureCatalog kinds,
                                 std::span<const world::Marker> territories) {
    _kinds = std::make_unique<const data::CreatureCatalog>(std::move(kinds));
    _herds.clear();
    for (const world::Marker& marker : territories) {
        const bool caged = marker.id.starts_with(kCagedPrefix);
        const data::CreatureDef* kind = _kinds->find(std::string_view(marker.id).substr(caged ? kCagedPrefix.size() : 0));
        if (kind == nullptr) {
            continue;
        }
        Herd herd;
        herd.kind = kind;
        herd.caged = caged;
        herd.home = toSpot(marker.position);
        herd.size = static_cast<std::uint8_t>(
            std::uniform_int_distribution<int>(kind->groupLeast, kind->groupMost)(_dice));
        _herds.push_back(std::move(herd));
    }
    return _herds.size();
}

std::vector<FaunaField::Bite> FaunaField::step(std::span<const Fighter> fighters,
                                               const sim::Terrain& terrain, bool night) {
    std::vector<Bite> bites;
    const Surroundings around{fighters, terrain, _dice, night};
    for (Herd& herd : _herds) {
        if (herd.caged && !_cagesOpen) {
            continue;
        }
        renew(herd, fighters, terrain);
        const double nearest = nearestFighter(herd.home, fighters);
        if (!herd.awake && nearest < kWakeRadius) {
            wake(herd, terrain);
        } else if (herd.awake && nearest > kSleepRadius) {
            sleep(herd);
        }
        for (Animal& animal : herd.animals) {
            if (animal.move == AnimalMove::Fall) {
                fallDown(animal, terrain);
            } else if (animal.move == AnimalMove::Dead) {
                ++animal.ticks;
            } else if (const auto blow = thinkAnimal(animal, around)) {
                bites.push_back({*blow, animal.at});
            }
            remember(animal);
        }
        shareTarget(herd);
        std::erase_if(herd.animals, isGone);
    }
    return bites;
}

void FaunaField::hearShot(const Spot& from, net::PlayerId shooter) {
    for (Herd& herd : _herds) {
        for (Animal& animal : herd.animals) {
            const double distance = flatDistance(animal.at, from);
            const bool hunter = animal.kind->temper == data::Temper::Hunter;
            if (animal.dead() || distance > (hunter ? kShotAttracts : kShotFrightens)) {
                continue;
            }
            if (hunter && !animal.target) {
                provoke(animal, from, shooter);
            } else if (!animal.kind->attack) {
                provoke(animal, from, std::nullopt);
            }
        }
    }
}

bool FaunaField::hurt(Herd& herd, Animal& animal, std::int32_t damage, const Fighter& by) {
    animal.health = std::max(0, animal.health - damage);
    if (animal.health == 0) {
        animal.play(animal.airborne() ? AnimalMove::Fall : AnimalMove::Dead);
        ++herd.missing;
        herd.renewTicks = std::max(herd.renewTicks, kRenewTicks);
    } else if (animal.move != AnimalMove::Attack && !animal.airborne()) {
        animal.play(AnimalMove::Hurt, kHurtSeconds);
    }
    for (Animal& other : herd.animals) {
        if (!other.dead()) {
            provoke(other, by.feet, by.id);
        }
    }
    return animal.health > 0;
}

void FaunaField::appendNearby(const std::array<std::int32_t, 3>& around,
                              std::vector<net::EntityState>& entities, std::size_t limit) const {
    const Spot eyes = toSpot(around);
    std::vector<std::pair<double, const Animal*>> near;
    for (const Herd& herd : _herds) {
        for (const Animal& animal : herd.animals) {
            const double distance = flatDistance(eyes, animal.at);
            if (distance < kSnapshotRadius) {
                near.emplace_back(distance, &animal);
            }
        }
    }
    std::ranges::sort(near);
    for (std::size_t i = 0; i < std::min(near.size(), kMaxShown) && entities.size() < limit; ++i) {
        const Animal& animal = *near[i].second;
        const auto flags = static_cast<std::uint8_t>(
            (animal.kind->rank << net::kAnimalSpeciesShift) | static_cast<std::uint8_t>(animal.move));
        entities.push_back({animal.id, net::EntityKind::Animal, toUnits(animal.at),
                            toYawUnits(animal.yaw), flags});
    }
}

void FaunaField::wake(Herd& herd, const sim::Terrain& terrain) {
    herd.awake = true;
    for (int i = herd.missing; i < herd.size; ++i) {
        addAnimal(herd, terrain);
    }
}

void FaunaField::sleep(Herd& herd) {
    herd.awake = false;
    herd.animals.clear();
}

/// Un tué est remplacé au bout d'un moment, jamais sous les yeux d'un joueur.
void FaunaField::renew(Herd& herd, std::span<const Fighter> fighters, const sim::Terrain& terrain) {
    if (herd.missing == 0) {
        return;
    }
    if (herd.renewTicks > 0) {
        --herd.renewTicks;
        return;
    }
    if (herd.awake && nearestFighter(herd.home, fighters) < kSnapshotRadius) {
        return;
    }
    --herd.missing;
    herd.renewTicks = kRenewTicks;
    if (herd.awake) {
        addAnimal(herd, terrain);
    }
}

void FaunaField::addAnimal(Herd& herd, const sim::Terrain& terrain) {
    const Surroundings around{{}, terrain, _dice};
    Animal animal;
    animal.id = static_cast<net::EntityId>(net::kFirstAnimalEntity + _nextId);
    _nextId = static_cast<std::uint16_t>((_nextId + 1) % net::kAnimalEntities);
    animal.kind = herd.kind;
    animal.home = herd.home;
    animal.at = herd.home;
    for (int i = 0; i < kSpotTries; ++i) {
        const double heading = around.draw(-std::numbers::pi, std::numbers::pi);
        Spot spot = moved(herd.home, heading, around.draw(0.5, kHerdSpread));
        spot.z = groundUnder({spot.x, spot.y, spot.z + 2.0}, terrain);
        const auto at = toUnits(spot);
        if (isDry(spot, terrain) && !terrain.isSolid(at[0], at[1], at[2] + 100, at[2] + 400)) {
            animal.at = spot;
            break;
        }
    }
    animal.yaw = around.draw(-std::numbers::pi, std::numbers::pi);
    animal.health = herd.kind->health;
    animal.play(firstMove(_dice), around.draw(1.0, 8.0));
    animal.trail.fill(animal.at);
    herd.animals.push_back(animal);
}

/// Dans une meute, celui qui a vu prévient les autres.
void FaunaField::shareTarget(Herd& herd) {
    if (herd.kind->temper != data::Temper::Hunter) {
        return;
    }
    const auto leader = std::ranges::find_if(herd.animals, [](const Animal& animal) {
        return !animal.dead() && animal.target && animal.boldTicks > ticksOf(0.8);
    });
    if (leader == herd.animals.end()) {
        return;
    }
    for (Animal& animal : herd.animals) {
        const bool able = animal.health * 4 >= animal.kind->health;
        if (!animal.dead() && !animal.target && able && isCalm(animal)) {
            animal.target = leader->target;
            animal.boldTicks = 0;
        }
    }
}

} // namespace odyssee::server

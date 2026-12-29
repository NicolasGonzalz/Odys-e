// Les animaux dans le monde (docs/FAUNE.md) : les faire vivre, recevoir leurs coups, les chasser.
#include "GameWorld.hpp"

#include "fauna/AnimalStrike.hpp"

#include <array>
#include <limits>
#include <string_view>

namespace odyssee::server {

namespace {

constexpr double kEverywhere = std::numeric_limits<double>::max();
constexpr double kHitNoticeRadius = 80.0; ///< qui voit et entend le coup

/// L'animal le plus proche que ce coup touche.
struct Quarry {
    Herd* herd = nullptr;
    Animal* animal = nullptr;
    double distance = kEverywhere;
};

Quarry aimedAt(std::vector<Herd>& herds, const sim::PlayerState& player,
               const data::AttackDef& attack, const sim::Terrain& terrain) {
    Quarry quarry;
    for (Herd& herd : herds) {
        for (Animal& animal : herd.animals) {
            const auto distance = distanceHit(animal, player, attack, terrain);
            // Une carcasse ne protège pas les vivants, et ne se dépèce pas à la flèche.
            if (!distance || (animal.dead() && attack.ammo)) {
                continue;
            }
            const double rank = *distance + (animal.dead() ? 100.0 : 0.0);
            if (rank < quarry.distance) {
                quarry = {&herd, &animal, rank};
            }
        }
    }
    return quarry;
}

} // namespace

std::size_t GameWorld::addAnimals(data::CreatureCatalog kinds) {
    return _fauna.populate(std::move(kinds), _territories);
}

void GameWorld::stepAnimals() {
    if (_fauna.herds().empty()) {
        return;
    }
    const std::vector<Fighter> fighters = fightersAround({}, kEverywhere);
    for (const FaunaField::Bite& bite : _fauna.step(fighters, _movement, _sky.clock.isNight())) {
        receiveBlow(bite.blow, bite.from);
    }
    stepCarving();
}

void GameWorld::hitAnimals(const PlayerControl& control, const Motion& motion,
                           const data::AttackDef& attack) {
    const Quarry quarry = aimedAt(_fauna.herds(), motion.state, attack, _movement);
    if (quarry.animal == nullptr) {
        return;
    }
    Animal& animal = *quarry.animal;
    if (animal.dead()) {
        carve(control, animal, attack.type == data::DamageType::Slash);
        return;
    }
    const std::int32_t damage = damageTo(*animal.kind, attack, quarry.distance);
    const Fighter hunter{control.id, toSpot(motion.state.position)};
    const Spot where = animal.at;
    const bool alive = _fauna.hurt(*quarry.herd, animal, damage, hunter);
    sendAround(where, kHitNoticeRadius,
               net::AnimalHit{animal.id, control.id,
                              alive ? net::AnimalHitKind::Wound : net::AnimalHitKind::Kill,
                              static_cast<std::uint16_t>(damage)});
}

/// Commence une entaille, sauf si la précédente n'est pas finie.
void GameWorld::carve(const PlayerControl& control, Animal& carcass, bool blade) {
    Carving& carving = carcass.carving;
    if (carving.ticks > 0) {
        return;
    }
    ++carving.cuts;
    carving.ticks = kCarveTicks;
    carving.by = control.id;
    carving.blade = blade;
    sendAround(carcass.at, kHitNoticeRadius,
               net::AnimalHit{carcass.id, control.id, net::AnimalHitKind::Carve, 0});
}

/// Avance les entailles en cours ; après la dernière, la carcasse laisse la place à son butin.
void GameWorld::stepCarving() {
    for (Herd& herd : _fauna.herds()) {
        std::erase_if(herd.animals, [this](Animal& animal) {
            Carving& carving = animal.carving;
            if (carving.ticks == 0 || --carving.ticks > 0 || carving.cuts < animal.kind->carves) {
                return false;
            }
            giveSpoils(animal);
            return true;
        });
    }
}

/// La viande (et la peau, avec une lame) va dans le sac de celui qui a dépecé.
void GameWorld::giveSpoils(const Animal& carcass) {
    const net::PlayerId player = carcass.carving.by;
    if (inventoryOf(player) == nullptr) {
        return; // parti entre-temps
    }
    note(player, net::NoteKind::Hunted, static_cast<std::uint16_t>(carcass.kind - _fauna.kinds().data()));
    for (const data::ItemStack& stack : spoilsOf(*carcass.kind, carcass.carving.blade)) {
        const std::uint16_t spare = giveItem(player, stack.item, stack.count);
        if (spare > 0) {
            _spares.emplace_back(player, data::ItemStack{stack.item, spare});
        }
    }
}

} // namespace odyssee::server

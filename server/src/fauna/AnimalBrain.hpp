#pragma once

#include "fauna/Animal.hpp"

#include <optional>

namespace odyssee::server {

/// Ce que fait un animal pendant un tick, selon son caractère (docs/FAUNE.md). Renvoie le coup qu'il
/// porte à un joueur, s'il en porte un.
[[nodiscard]] std::optional<Blow> thinkAnimal(Animal& animal, const Surroundings& around);

/// Quelqu'un vient de le blesser (il lui reste de la vie) ou de faire du bruit tout près.
void provoke(Animal& animal, const Spot& from, std::optional<net::PlayerId> by);

/// Rien ne l'inquiète : il se repose, broute ou flâne sur son territoire. (CalmBrain.cpp)
void strollAbout(Animal& animal, const Surroundings& around);
/// Vrai s'il est au repos ou flâne : on peut l'interrompre. (CalmBrain.cpp)
[[nodiscard]] bool isCalm(const Animal& animal);
/// Court droit à l'opposé de `goal` (là d'où vient le danger). (TimidBrain.cpp)
void fleeFromGoal(Animal& animal, const Surroundings& around);

void thinkTimid(Animal& animal, const Surroundings& around);                       // TimidBrain.cpp
[[nodiscard]] std::optional<Blow> thinkFighter(Animal& animal, const Surroundings& around); // FightBrain.cpp
void thinkBird(Animal& bird, const Surroundings& around);                          // BirdBrain.cpp
/// Un oiseau tué en vol tombe jusqu'au sol. (BirdBrain.cpp)
void fallDown(Animal& bird, const sim::Terrain& terrain);

} // namespace odyssee::server

#pragma once

#include "GameWorld.hpp"

#include <string>

namespace odyssee::server {

/// Peuple les territoires de la carte avec les animaux de data/creatures.txt. Faux si le fichier existe
/// mais est invalide ; absent, le monde n'a simplement pas d'animaux.
[[nodiscard]] bool populateAnimals(GameWorld& world, const std::string& dataDir);

} // namespace odyssee::server

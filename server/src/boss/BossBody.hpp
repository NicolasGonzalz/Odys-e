#pragma once

#include "boss/Boss.hpp"

namespace odyssee::server {

/// Le point de l'axe de son corps, de la queue au nez, le plus proche de `spot` : c'est de là qu'on mesure s'il touche.
[[nodiscard]] Spot nearestOnBody(const Boss& boss, const Spot& spot);

} // namespace odyssee::server

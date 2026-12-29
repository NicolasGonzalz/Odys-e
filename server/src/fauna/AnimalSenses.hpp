#pragma once

#include "fauna/Animal.hpp"

namespace odyssee::server {

/// À quelle distance il remarque ce survivant : plus loin s'il court, bien moins accroupi ou dans son dos.
[[nodiscard]] double noticeDistance(const Animal& animal, const Fighter& fighter);

/// Le plus proche survivant qu'il remarque (assez près, et pas caché derrière un mur ou une butte).
[[nodiscard]] const Fighter* noticed(const Animal& animal, const Surroundings& around);

/// Vrai une fois sur quelques ticks : regarder autour de soi coûte cher, inutile de le faire à chacun.
[[nodiscard]] bool isLookingUp(const Animal& animal);

} // namespace odyssee::server

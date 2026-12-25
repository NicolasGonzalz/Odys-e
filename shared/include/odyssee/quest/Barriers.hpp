#pragma once

#include "odyssee/quest/Milestone.hpp"
#include "odyssee/sim/Barrier.hpp"
#include "odyssee/world/WorldFile.hpp"

#include <span>
#include <string_view>
#include <vector>

namespace odyssee::quest {

/// Ce qui ferme le passage tant que la trame n'a pas avancé. Sa place est dans la carte : les marqueurs
/// MarkerKind::Barrier de même nom, reliés dans l'ordre du fichier.
struct BarrierDef {
    std::string_view id;
    Milestones opens;        ///< il s'ouvre une fois toutes ces étapes franchies
    std::int32_t half = 0;   ///< demi-épaisseur, 1/256 m
    std::int32_t below = 0;  ///< sous ses marqueurs
    std::int32_t height = 0; ///< au-dessus
};

[[nodiscard]] std::span<const BarrierDef> barrierDefs();

/// Les murs encore debout. Serveur et client font le même calcul : la prédiction ne diverge pas.
[[nodiscard]] std::vector<sim::Barrier> closedBarriers(std::span<const world::Marker> markers, Milestones done);

} // namespace odyssee::quest

#pragma once

#include "Inventory.hpp"
#include "Vitals.hpp"

#include "odyssee/data/Catalog.hpp"

#include <cstdint>

namespace odyssee::server {

/// Composant : le masque à gaz du joueur, et ce qu'il reste à la cartouche en place.
struct GasMask {
    bool worn = false;
    std::int32_t filter = VitalsTuning::kVitalScale; ///< un masque neuf a sa cartouche

    friend bool operator==(const GasMask&, const GasMask&) = default;
};

/// Met ou enlève le masque (touche G). Sans masque dans le sac, il reste enlevé.
void toggleMask(GasMask& mask, const Inventory& inventory, const data::Catalog& catalog);

/// Un tick dans `gas` (0 à 100). Le filtre s'use tant qu'il arrête quelque chose ; vide, une
/// cartouche du sac le remplace. Renvoie le gaz réellement respiré : 0 si le masque protège.
[[nodiscard]] std::int32_t breatheThrough(GasMask& mask, Inventory& inventory,
                                          const data::Catalog& catalog, std::int32_t gas);

} // namespace odyssee::server

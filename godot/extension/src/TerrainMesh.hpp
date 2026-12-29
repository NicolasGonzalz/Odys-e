// Maillage d'un bloc du relief (fichier monde), pour l'affichage seulement : la simulation lit
// le relief directement (world::WorldTerrain), jamais ce maillage.
#pragma once

#include "odyssee/world/WorldFile.hpp"

#include <godot_cpp/classes/array_mesh.hpp>
#include <godot_cpp/classes/ref.hpp>

#include <cstdint>

namespace odyssee::godot {

/// Le bloc (chunkX, chunkY) du relief, un point toutes les `step` cases (1 = pleine résolution).
/// Les cases percées (grottes) ne sont creusées qu'en pleine résolution. Une jupe descend le long
/// des bords pour cacher les fentes entre blocs de résolutions différentes. UV : position sur la
/// carte entière (0 à 1), pour la texture de couleurs de tools/worldgen.
[[nodiscard]] ::godot::Ref<::godot::ArrayMesh>
buildTerrainChunk(const world::WorldFile& world, std::uint32_t chunkX, std::uint32_t chunkY,
                  std::uint32_t step);

} // namespace odyssee::godot

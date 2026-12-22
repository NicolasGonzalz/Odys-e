#include "TerrainMesh.hpp"

#include "odyssee/net/Quantize.hpp"

#include <godot_cpp/classes/mesh.hpp>
#include <godot_cpp/variant/array.hpp>
#include <godot_cpp/variant/packed_int32_array.hpp>
#include <godot_cpp/variant/packed_vector2_array.hpp>
#include <godot_cpp/variant/packed_vector3_array.hpp>

#include <algorithm>
#include <cstddef>
#include <vector>

namespace odyssee::godot {

namespace {

using ::godot::Vector2;
using ::godot::Vector3;

constexpr float kUnitsPerMeter = net::kPositionUnitsPerMeter;

/// Les colonnes (ou lignes) de points d'un bloc : une toutes les `step` cases, plus le bord.
std::vector<std::uint32_t> pointsAlong(std::uint32_t first, std::uint32_t last, std::uint32_t step) {
    std::vector<std::uint32_t> points;
    for (std::uint32_t index = first; index < last; index += step) {
        points.push_back(index);
    }
    points.push_back(last);
    return points;
}

class ChunkBuilder {
  public:
    ChunkBuilder(const world::WorldFile& world, std::vector<std::uint32_t> cols,
                 std::vector<std::uint32_t> rows, std::uint32_t step)
        : _world(world), _terrain(world.terrain), _cols(std::move(cols)), _rows(std::move(rows)),
          _step(step) {}

    ::godot::Ref<::godot::ArrayMesh> build() {
        addSurfacePoints();
        addSurfaceTriangles();
        addSkirts();
        return finish();
    }

  private:
    [[nodiscard]] float heightAt(std::uint32_t col, std::uint32_t row) const {
        return static_cast<float>(_terrain.height(col, row)) / kUnitsPerMeter;
    }

    [[nodiscard]] Vector3 pointAt(std::uint32_t col, std::uint32_t row) const {
        const float quad = static_cast<float>(_terrain.quadSize) / kUnitsPerMeter;
        return {static_cast<float>(col) * quad, heightAt(col, row), static_cast<float>(row) * quad};
    }

    // Pente mesurée sur l'écart entre points du bloc : lisse à toutes les résolutions.
    [[nodiscard]] Vector3 normalAt(std::uint32_t col, std::uint32_t row) const {
        const auto c = static_cast<std::int64_t>(col);
        const auto r = static_cast<std::int64_t>(row);
        const auto s = static_cast<std::int64_t>(_step);
        const float span = 2.0f * static_cast<float>(_step * _terrain.quadSize);
        const float dx = static_cast<float>(_terrain.height(c + s, r) - _terrain.height(c - s, r)) / span;
        const float dz = static_cast<float>(_terrain.height(c, r + s) - _terrain.height(c, r - s)) / span;
        return Vector3(-dx, 1.0f, -dz).normalized();
    }

    [[nodiscard]] Vector2 uvAt(std::uint32_t col, std::uint32_t row) const {
        return {static_cast<float>(col) / static_cast<float>(_terrain.quadsX),
                static_cast<float>(row) / static_cast<float>(_terrain.quadsY)};
    }

    void addVertex(std::uint32_t col, std::uint32_t row, float drop) {
        _vertices.push_back(pointAt(col, row) - Vector3(0.0f, drop, 0.0f));
        _normals.push_back(normalAt(col, row));
        _uvs.push_back(uvAt(col, row));
    }

    void addSurfacePoints() {
        for (const std::uint32_t row : _rows) {
            for (const std::uint32_t col : _cols) {
                addVertex(col, row, 0.0f);
            }
        }
    }

    [[nodiscard]] std::int32_t surfaceIndex(std::size_t i, std::size_t j) const {
        return static_cast<std::int32_t>(j * _cols.size() + i);
    }

    void addTriangle(std::int32_t a, std::int32_t b, std::int32_t c) {
        _indices.push_back(a);
        _indices.push_back(b);
        _indices.push_back(c);
    }

    [[nodiscard]] bool isHole(std::size_t i, std::size_t j) const {
        return _step == 1 && _world.isHole({_cols[i], _rows[j]});
    }

    // Godot : faces avant dans le sens horaire vu de dehors (ici, du dessus). Même diagonale que
    // la simulation (HeightField::surfaceHeight) : de (col, row) à (col + 1, row + 1).
    void addSurfaceTriangles() {
        for (std::size_t j = 0; j + 1 < _rows.size(); ++j) {
            for (std::size_t i = 0; i + 1 < _cols.size(); ++i) {
                if (isHole(i, j)) {
                    continue;
                }
                const std::int32_t topLeft = surfaceIndex(i, j);
                const std::int32_t topRight = surfaceIndex(i + 1, j);
                const std::int32_t bottomRight = surfaceIndex(i + 1, j + 1);
                const std::int32_t bottomLeft = surfaceIndex(i, j + 1);
                addTriangle(topLeft, topRight, bottomRight);
                addTriangle(topLeft, bottomRight, bottomLeft);
            }
        }
    }

    // Une jupe par bord : chaque point du bord est doublé plus bas, et les deux rangées reliées.
    // Le matériau du relief affiche les deux faces : le sens des triangles n'importe pas ici.
    void addSkirt(const std::vector<std::int32_t>& edge) {
        const float quad = static_cast<float>(_terrain.quadSize) / kUnitsPerMeter;
        const float drop = std::max(2.0f, 2.0f * static_cast<float>(_step) * quad);
        const auto first = static_cast<std::int32_t>(_vertices.size());
        for (const std::int32_t top : edge) {
            const auto i = static_cast<std::size_t>(top) % _cols.size();
            const auto j = static_cast<std::size_t>(top) / _cols.size();
            addVertex(_cols[i], _rows[j], drop);
        }
        for (std::size_t k = 0; k + 1 < edge.size(); ++k) {
            const auto bottom = first + static_cast<std::int32_t>(k);
            addTriangle(edge[k], edge[k + 1], bottom + 1);
            addTriangle(edge[k], bottom + 1, bottom);
        }
    }

    void addSkirts() {
        std::vector<std::int32_t> north, south, west, east;
        for (std::size_t i = 0; i < _cols.size(); ++i) {
            north.push_back(surfaceIndex(i, 0));
            south.push_back(surfaceIndex(i, _rows.size() - 1));
        }
        for (std::size_t j = 0; j < _rows.size(); ++j) {
            west.push_back(surfaceIndex(0, j));
            east.push_back(surfaceIndex(_cols.size() - 1, j));
        }
        addSkirt(north);
        addSkirt(south);
        addSkirt(west);
        addSkirt(east);
    }

    [[nodiscard]] ::godot::Ref<::godot::ArrayMesh> finish() const {
        ::godot::Array arrays;
        arrays.resize(::godot::Mesh::ARRAY_MAX);
        arrays[::godot::Mesh::ARRAY_VERTEX] = _vertices;
        arrays[::godot::Mesh::ARRAY_NORMAL] = _normals;
        arrays[::godot::Mesh::ARRAY_TEX_UV] = _uvs;
        arrays[::godot::Mesh::ARRAY_INDEX] = _indices;
        ::godot::Ref<::godot::ArrayMesh> mesh;
        mesh.instantiate();
        mesh->add_surface_from_arrays(::godot::Mesh::PRIMITIVE_TRIANGLES, arrays);
        return mesh;
    }

    const world::WorldFile& _world;
    const world::HeightField& _terrain;
    std::vector<std::uint32_t> _cols;
    std::vector<std::uint32_t> _rows;
    std::uint32_t _step;
    ::godot::PackedVector3Array _vertices;
    ::godot::PackedVector3Array _normals;
    ::godot::PackedVector2Array _uvs;
    ::godot::PackedInt32Array _indices;
};

} // namespace

::godot::Ref<::godot::ArrayMesh> buildTerrainChunk(const world::WorldFile& world,
                                                   std::uint32_t chunkX, std::uint32_t chunkY,
                                                   std::uint32_t step) {
    const world::HeightField& terrain = world.terrain;
    if (chunkX >= terrain.chunksX || chunkY >= terrain.chunksY || step == 0) {
        return {};
    }
    const std::uint32_t size = terrain.chunkQuads;
    const std::uint32_t col0 = chunkX * size;
    const std::uint32_t row0 = chunkY * size;
    ChunkBuilder builder(world, pointsAlong(col0, std::min(col0 + size, terrain.quadsX), step),
                         pointsAlong(row0, std::min(row0 + size, terrain.quadsY), step), step);
    return builder.build();
}

} // namespace odyssee::godot

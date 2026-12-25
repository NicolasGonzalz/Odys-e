// La carte (fichier monde) côté Godot : le même sol que celui du serveur, pour la prédiction,
// et de quoi l'afficher (blocs du relief, volumes du blockout, marqueurs).
#pragma once

#include "odyssee/sim/Terrain.hpp"
#include "odyssee/world/WorldTerrain.hpp"

#include <godot_cpp/classes/array_mesh.hpp>
#include <godot_cpp/classes/ref_counted.hpp>
#include <godot_cpp/variant/array.hpp>
#include <godot_cpp/variant/string.hpp>
#include <godot_cpp/variant/vector2.hpp>
#include <godot_cpp/variant/vector2i.hpp>

#include <cstdint>
#include <memory>

namespace odyssee::godot {

/// Sans carte chargée : sol plat provisoire (comme le serveur sans fichier monde).
class OdysseeWorld : public ::godot::RefCounted {
    GDCLASS(OdysseeWorld, ::godot::RefCounted)

  public:
    OdysseeWorld();

    /// Lit un fichier monde (chemin du système, pas `res://`). Faux en cas d'erreur (get_error).
    bool load(const ::godot::String& path);
    [[nodiscard]] bool is_loaded() const { return _map != nullptr; }
    [[nodiscard]] ::godot::String get_error() const { return _error; }

    /// Taille de la carte en mètres : x vers l'est, y vers le sud (le Z de Godot).
    [[nodiscard]] ::godot::Vector2 get_size() const;
    [[nodiscard]] ::godot::Vector2i get_chunk_count() const;
    /// Côté d'un bloc du relief, en mètres.
    [[nodiscard]] float get_chunk_meters() const;
    [[nodiscard]] ::godot::Ref<::godot::ArrayMesh> build_chunk_mesh(int chunkX, int chunkY,
                                                                    int step) const;

    /// Hauteur du sol (relief ou dessus d'un volume) sous des pieds en `feet`, en mètres.
    [[nodiscard]] float ground_below(const ::godot::Vector3& feet) const;
    /// Pareil sans les volumes du décor : pour poser les modèles du décor sur le sol.
    [[nodiscard]] float ground_below_without_decor(const ::godot::Vector3& feet) const;
    /// Vrai si un volume du décor couvre ce point (x, z Godot) : rien n'y pousse.
    [[nodiscard]] bool is_under_decor(const ::godot::Vector3& point) const;

    /// Volumes de collision : {center, size, rotation_y, cylinder, decor}, en mètres (repère
    /// Godot). `decor` : volume d'un élément du décor (le client montre son modèle, pas le bloc).
    [[nodiscard]] ::godot::Array get_boxes() const;
    /// Marqueurs : {kind, id, position, heading}. kind : 0 apparition, 1 lieu, 2 grotte.
    [[nodiscard]] ::godot::Array get_markers() const;

    // --- C++ seulement ---------------------------------------------------------------------------
    [[nodiscard]] const sim::Terrain& terrain() const;
    [[nodiscard]] std::span<const world::Marker> markers() const;
    /// Empreinte de la carte chargée (world::kNoMapFingerprint sans carte).
    [[nodiscard]] std::uint64_t fingerprint() const;

  protected:
    static void _bind_methods();

  private:
    std::unique_ptr<world::WorldTerrain> _map;
    sim::FlatTerrain _flat;
    ::godot::String _error;
};

} // namespace odyssee::godot

// Les données du jeu (data/) côté Godot : objets, ressources, recettes, histoire. Les mêmes
// fichiers que le serveur : les rangs qui circulent sur le réseau y renvoient.
#pragma once

#include "odyssee/data/Catalog.hpp"
#include "odyssee/data/CreatureCatalog.hpp"
#include "odyssee/data/ResourceCatalog.hpp"
#include "odyssee/data/StoryCatalog.hpp"

#include <godot_cpp/classes/ref_counted.hpp>
#include <godot_cpp/variant/array.hpp>
#include <godot_cpp/variant/dictionary.hpp>
#include <godot_cpp/variant/packed_string_array.hpp>
#include <godot_cpp/variant/string.hpp>

#include <optional>

namespace odyssee::godot {

class OdysseeCatalog : public ::godot::RefCounted {
    GDCLASS(OdysseeCatalog, ::godot::RefCounted)

  public:
    /// Lit items.txt, recipes.txt, resources.txt, creatures.txt et story.txt. Faux à la première erreur.
    bool load(const ::godot::String& dataDir);
    [[nodiscard]] ::godot::String get_error() const { return _error; }

    [[nodiscard]] ::godot::Array get_items() const;
    /// L'objet de ce rang (dictionnaire vide s'il n'existe pas).
    [[nodiscard]] ::godot::Dictionary get_item(int index) const;
    [[nodiscard]] ::godot::Array get_resource_types() const;
    /// Les animaux, dans l'ordre de leur numéro sur le réseau.
    [[nodiscard]] ::godot::Array get_creatures() const;
    [[nodiscard]] ::godot::Array get_recipes() const;
    [[nodiscard]] ::godot::Array get_survivors() const;
    /// Texte d'introduction pour ce survivant (un paragraphe par élément).
    [[nodiscard]] ::godot::PackedStringArray get_intro(int survivor) const;
    [[nodiscard]] ::godot::Dictionary get_clue(int index) const;
    /// Les étapes du fil de l'histoire : {number, text}.
    [[nodiscard]] ::godot::Array get_steps() const;
    [[nodiscard]] int get_clue_count() const;

    // --- C++ seulement ---------------------------------------------------------------------------
    [[nodiscard]] const data::Catalog* items() const { return _items ? &*_items : nullptr; }
    [[nodiscard]] const data::ResourceCatalog* resources() const {
        return _resources ? &*_resources : nullptr;
    }
    [[nodiscard]] const data::StoryCatalog* story() const { return _story ? &*_story : nullptr; }

  protected:
    static void _bind_methods();

  private:
    bool fail(const ::godot::String& what, const std::optional<data::DataError>& error);

    std::optional<data::Catalog> _items;
    std::optional<data::ResourceCatalog> _resources;
    std::optional<data::CreatureCatalog> _creatures;
    std::optional<data::StoryCatalog> _story;
    ::godot::String _error;
};

} // namespace odyssee::godot

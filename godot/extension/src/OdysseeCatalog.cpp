#include "OdysseeCatalog.hpp"

#include "CatalogDescriptions.hpp"
#include "TextConvert.hpp"

#include <godot_cpp/core/class_db.hpp>
#include <godot_cpp/variant/utility_functions.hpp>

#include <string>
#include <utility>

namespace odyssee::godot {

using ::godot::Array;
using ::godot::ClassDB;
using ::godot::D_METHOD;
using ::godot::Dictionary;
using ::godot::String;

bool OdysseeCatalog::load(const String& dataDir) {
    const std::string dir = toUtf8(dataDir);
    auto items = data::Catalog::fromDirectory(dir);
    if (!items.catalog) {
        return fail("objets", items.error);
    }
    _items = std::move(items.catalog);
    auto resources = data::ResourceCatalog::fromDirectory(dir, *_items);
    if (!resources.catalog) {
        return fail("ressources", resources.error);
    }
    _resources = std::move(resources.catalog);
    auto creatures = data::CreatureCatalog::fromDirectory(dir, *_items);
    if (!creatures.catalog) {
        return fail("animaux", creatures.error);
    }
    _creatures = std::move(creatures.catalog);
    auto story = data::StoryCatalog::fromDirectory(dir);
    if (!story.catalog) {
        return fail("histoire", story.error);
    }
    _story = std::move(story.catalog);
    _error = String();
    return true;
}

bool OdysseeCatalog::fail(const String& what, const std::optional<data::DataError>& error) {
    const String why = error ? toGodot(error->describe()) : String("erreur inconnue");
    _error = what + String(" : ") + why;
    ::godot::UtilityFunctions::push_warning(toGodot("Données non chargées, ") + _error);
    return false;
}

Array OdysseeCatalog::get_items() const {
    Array shown;
    if (_items) {
        for (const data::ItemDef& item : _items->items()) {
            shown.push_back(describeItem(item, *_items));
        }
    }
    return shown;
}

Dictionary OdysseeCatalog::get_item(int index) const {
    if (!_items || index < 0 || index > 0xFFFF) {
        return {};
    }
    const data::ItemDef* item = _items->item(data::ItemId{static_cast<std::uint16_t>(index)});
    return item ? describeItem(*item, *_items) : Dictionary();
}

Array OdysseeCatalog::get_resource_types() const {
    Array shown;
    if (_resources) {
        for (const data::ResourceDef& type : _resources->types()) {
            shown.push_back(describeResourceType(type, items()));
        }
    }
    return shown;
}

Array OdysseeCatalog::get_creatures() const {
    Array shown;
    if (_creatures) {
        for (const data::CreatureDef& creature : _creatures->creatures()) {
            shown.push_back(describeCreature(creature));
        }
    }
    return shown;
}

Array OdysseeCatalog::get_recipes() const {
    Array shown;
    if (_items) {
        for (std::size_t index = 0; index < _items->recipes().size(); ++index) {
            shown.push_back(describeRecipe(*_items, index));
        }
    }
    return shown;
}

Array OdysseeCatalog::get_survivors() const {
    Array shown;
    if (_story) {
        for (const data::SurvivorDef& survivor : _story->survivors()) {
            shown.push_back(describeSurvivor(survivor));
        }
    }
    return shown;
}

::godot::PackedStringArray OdysseeCatalog::get_intro(int survivor) const {
    ::godot::PackedStringArray lines;
    if (_story && survivor >= 0 && survivor < 0xFF) {
        for (const std::string& line : _story->introFor(data::SurvivorId{static_cast<std::uint8_t>(survivor)})) {
            lines.push_back(toGodot(line));
        }
    }
    return lines;
}

Dictionary OdysseeCatalog::get_clue(int index) const {
    if (!_story || index < 0 || index > 0xFFFF) {
        return {};
    }
    const data::ClueDef* clue = _story->clue(data::ClueId{static_cast<std::uint16_t>(index)});
    return clue ? describeClue(*clue) : Dictionary();
}

Array OdysseeCatalog::get_steps() const {
    Array steps;
    if (_story) {
        for (const data::StepDef& step : _story->steps()) {
            Dictionary shown;
            shown["number"] = static_cast<int>(step.number);
            shown["text"] = toGodot(step.text);
            steps.push_back(shown);
        }
    }
    return steps;
}

int OdysseeCatalog::get_clue_count() const {
    return _story ? static_cast<int>(_story->clues().size()) : 0;
}

void OdysseeCatalog::_bind_methods() {
    ClassDB::bind_method(D_METHOD("load", "data_dir"), &OdysseeCatalog::load);
    ClassDB::bind_method(D_METHOD("get_error"), &OdysseeCatalog::get_error);
    ClassDB::bind_method(D_METHOD("get_items"), &OdysseeCatalog::get_items);
    ClassDB::bind_method(D_METHOD("get_item", "index"), &OdysseeCatalog::get_item);
    ClassDB::bind_method(D_METHOD("get_resource_types"), &OdysseeCatalog::get_resource_types);
    ClassDB::bind_method(D_METHOD("get_creatures"), &OdysseeCatalog::get_creatures);
    ClassDB::bind_method(D_METHOD("get_recipes"), &OdysseeCatalog::get_recipes);
    ClassDB::bind_method(D_METHOD("get_survivors"), &OdysseeCatalog::get_survivors);
    ClassDB::bind_method(D_METHOD("get_intro", "survivor"), &OdysseeCatalog::get_intro);
    ClassDB::bind_method(D_METHOD("get_clue", "index"), &OdysseeCatalog::get_clue);
    ClassDB::bind_method(D_METHOD("get_clue_count"), &OdysseeCatalog::get_clue_count);
    ClassDB::bind_method(D_METHOD("get_steps"), &OdysseeCatalog::get_steps);
}

} // namespace odyssee::godot

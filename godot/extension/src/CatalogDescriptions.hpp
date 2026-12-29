// Les définitions de data/ (objets, recettes, survivants, indices) en dictionnaires GDScript.
#pragma once

#include "odyssee/data/Catalog.hpp"
#include "odyssee/data/CreatureDef.hpp"
#include "odyssee/data/ResourceDef.hpp"
#include "odyssee/data/StoryDef.hpp"

#include <godot_cpp/variant/dictionary.hpp>

namespace odyssee::godot {

/// {index, key, name, category, model, icon}. `icon` : nom de base du modèle (`hache_pierre`),
/// celui de l'icône dans art/exports/icones.
[[nodiscard]] ::godot::Dictionary describeItem(const data::ItemDef& item, const data::Catalog& catalog);

/// {index, key, name, shape}.
[[nodiscard]] ::godot::Dictionary describeResourceType(const data::ResourceDef& type,
                                                        const data::Catalog* items);

/// {index, key, name, station, ingredients, seconds, category, output, inputs}. `output` et
/// chaque entrée de `inputs` : {key, name, icon, count}.
[[nodiscard]] ::godot::Dictionary describeRecipe(const data::Catalog& catalog, std::size_t index);

/// {index, key, name, model}. `model` : nom de base dans art/exports/faune.
[[nodiscard]] ::godot::Dictionary describeCreature(const data::CreatureDef& creature);

/// {index, key, name, capsule, specialty, skill, awakening}.
[[nodiscard]] ::godot::Dictionary describeSurvivor(const data::SurvivorDef& survivor);

/// {index, key, title, date, text, memory, generic, data, owner} (`owner` : -1 si commun).
[[nodiscard]] ::godot::Dictionary describeClue(const data::ClueDef& clue);

} // namespace odyssee::godot

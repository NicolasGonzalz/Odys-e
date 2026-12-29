#include "CatalogDescriptions.hpp"

#include "QuestView.hpp"
#include "TextConvert.hpp"

#include "odyssee/core/Config.hpp"
#include "odyssee/quest/Mechanism.hpp"

#include <godot_cpp/variant/array.hpp>
#include <godot_cpp/variant/variant.hpp>

#include <string>

namespace odyssee::godot {

using ::godot::Array;
using ::godot::Dictionary;
using ::godot::String;

namespace {

/// « ressources/buche » → « buche ».
String iconOf(const data::ItemDef& item) {
    const auto slash = item.model.find_last_of('/');
    return toGodot(slash == std::string::npos ? item.model : item.model.substr(slash + 1));
}

Dictionary describeStack(const data::Catalog& catalog, const data::ItemStack& stack) {
    Dictionary shown;
    shown["count"] = static_cast<int>(stack.count);
    if (const data::ItemDef* item = catalog.item(stack.item)) {
        shown["key"] = toGodot(item->key);
        shown["name"] = toGodot(item->name);
        shown["icon"] = iconOf(*item);
    }
    return shown;
}

/// « 1 Bâton, 2 Pierre ».
String ingredientsText(const data::Catalog& catalog, const data::RecipeDef& recipe) {
    std::string text;
    for (const data::ItemStack& input : recipe.inputs) {
        const data::ItemDef* item = catalog.item(input.item);
        text += (text.empty() ? "" : ", ") + std::to_string(input.count) + " " + (item ? item->name : "?");
    }
    return toGodot(text);
}

} // namespace

Dictionary describeItem(const data::ItemDef& item, const data::Catalog& catalog) {
    Dictionary shown;
    shown["index"] = static_cast<int>(item.id.value);
    shown["key"] = toGodot(item.key);
    shown["name"] = toGodot(item.name);
    shown["stack"] = static_cast<int>(item.maxStack);
    shown["category"] = toGodot(data::itemCategoryName(item.category));
    shown["model"] = toGodot(item.model);
    shown["icon"] = iconOf(item);
    shown["eat"] = static_cast<int>(item.eat);
    shown["drink"] = static_cast<int>(item.drink);
    shown["heal"] = static_cast<int>(item.heal);
    shown["hurt"] = static_cast<int>(item.hurt);
    shown["warmth"] = static_cast<int>(item.warmth);
    shown["filter"] = static_cast<int>(item.filter);
    shown["mask"] = item.mask;
    shown["fillable"] = item.fill.has_value();
    shown["magazine"] = item.attack ? static_cast<int>(item.attack->magazine) : 0;
    const data::ItemDef* ammo = item.attack && item.attack->ammo ? catalog.item(*item.attack->ammo) : nullptr;
    shown["ammo"] = ammo ? toGodot(ammo->key) : String();
    return shown;
}

Dictionary describeResourceType(const data::ResourceDef& type, const data::Catalog* items) {
    const data::ItemDef* item = items ? items->item(type.yield.item) : nullptr;
    Dictionary shown;
    shown["index"] = static_cast<int>(type.id.value);
    shown["key"] = toGodot(type.key);
    shown["name"] = toGodot(type.name);
    shown["shape"] = toGodot(data::resourceShapeName(type.shape));
    shown["item_model"] = item ? toGodot(item->model) : String();
    shown["hits"] = static_cast<int>(type.hits);
    shown["hit_seconds"] = static_cast<float>(type.hitTicks) / static_cast<float>(kTickRate);
    return shown;
}

Dictionary describeRecipe(const data::Catalog& catalog, std::size_t index) {
    const data::RecipeDef& recipe = catalog.recipes()[index];
    const data::ItemDef* output = catalog.item(recipe.output.item);
    Dictionary shown;
    shown["index"] = static_cast<int>(index);
    shown["key"] = toGodot(recipe.key);
    shown["name"] = toGodot(output ? output->name : recipe.key);
    shown["station"] = toGodot(data::stationName(recipe.station));
    shown["ingredients"] = ingredientsText(catalog, recipe);
    shown["seconds"] = static_cast<float>(recipe.ticks) / static_cast<float>(kTickRate);
    shown["category"] = output ? toGodot(data::itemCategoryName(output->category)) : String();
    shown["output"] = describeStack(catalog, recipe.output);
    Array inputs;
    for (const data::ItemStack& input : recipe.inputs) {
        inputs.push_back(describeStack(catalog, input));
    }
    shown["inputs"] = inputs;
    // Une pièce de la trame : l'étape qu'elle franchit, et celles qu'il faut avant.
    shown["milestone"] = recipe.milestone ? toGodot(quest::keyOf(*recipe.milestone)) : String();
    shown["needs"] = recipe.milestone ? keysOf(quest::needsOf(*recipe.milestone)) : ::godot::PackedStringArray();
    return shown;
}

Dictionary describeCreature(const data::CreatureDef& creature) {
    Dictionary shown;
    shown["index"] = static_cast<int>(creature.rank);
    shown["key"] = toGodot(creature.key);
    shown["name"] = toGodot(creature.name);
    shown["model"] = toGodot(creature.model);
    return shown;
}

Dictionary describeSurvivor(const data::SurvivorDef& survivor) {
    Dictionary shown;
    shown["index"] = static_cast<int>(survivor.id.value);
    shown["key"] = toGodot(survivor.key);
    shown["name"] = toGodot(survivor.name);
    shown["capsule"] = toGodot(survivor.capsule);
    shown["specialty"] = toGodot(survivor.specialty);
    shown["skill"] = toGodot(survivor.skill);
    shown["awakening"] = toGodot(survivor.awakening);
    return shown;
}

Dictionary describeClue(const data::ClueDef& clue) {
    Dictionary shown;
    shown["index"] = static_cast<int>(clue.id.value);
    shown["key"] = toGodot(clue.key);
    shown["title"] = toGodot(clue.title);
    shown["date"] = toGodot(clue.date);
    shown["text"] = toGodot(clue.text);
    shown["memory"] = toGodot(clue.memory);
    shown["generic"] = toGodot(clue.generic);
    shown["data"] = clue.support == data::ClueSupport::Data;
    shown["owner"] = clue.owner ? static_cast<int>(clue.owner->value) : -1;
    return shown;
}

} // namespace odyssee::godot

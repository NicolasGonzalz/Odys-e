#include "OdysseeSession.hpp"

#include "CatalogDescriptions.hpp"
#include "TextConvert.hpp"
#include "Units.hpp"

#include "odyssee/net/Quantize.hpp"
#include "odyssee/core/Config.hpp"
#include "odyssee/data/StationKind.hpp"
#include "odyssee/data/StoryDef.hpp"
#include "odyssee/quest/Mechanism.hpp"
#include "odyssee/sim/DayClock.hpp"

#include <godot_cpp/core/class_db.hpp>
#include <godot_cpp/variant/dictionary.hpp>
#include <godot_cpp/variant/vector2i.hpp>

#include <variant>

namespace odyssee::godot {

using ::godot::Array;
using ::godot::ClassDB;
using ::godot::D_METHOD;
using ::godot::Dictionary;
using ::godot::String;

void OdysseeSession::setup(const ::godot::Ref<OdysseeConnection>& connection,
                           const ::godot::Ref<OdysseeCatalog>& catalog) {
    _connection = connection;
    _catalog = catalog;
    forgetSession();
}

void OdysseeSession::poll() {
    if (_connection.is_null()) {
        return;
    }
    if (_session != _connection->sessionId() || !_connection->connected()) {
        if (_inventory || _survivors) {
            forgetSession(); // déconnecté, ou nouvelle partie : rien ne reste de l'ancienne
        }
        _session = _connection->sessionId();
    }
    for (const net::GameEvent& event : _connection->takeEvents()) {
        std::visit(*this, event);
    }
    _greeting = false;
}

void OdysseeSession::forgetSession() {
    _inventory.reset();
    _chest = {};
    _survivors.reset();
    _looks.fill(std::nullopt);
    _journal.clear();
    _notes.clear();
    _sky.reset();
    _map.clear();
    _quest.clear();
    emit_signal("inventory_changed");
    emit_signal("map_changed");
}

void OdysseeSession::operator()(const net::InventoryContents& contents) {
    _inventory = contents; // le serveur renvoie tout à chaque changement
    emit_signal("inventory_changed");
}

void OdysseeSession::operator()(const net::CraftStatus& status) {
    const float seconds = static_cast<float>(status.ticks) / static_cast<float>(kTickRate);
    emit_signal("craft_changed", recipeKey(status.recipe), static_cast<int>(status.outcome), seconds);
}

void OdysseeSession::operator()(const net::PlayerDied& died) {
    emit_signal("player_died", died.bag != 0); // 0 : rien à laisser, pas de sac
}

void OdysseeSession::operator()(const net::SurvivorStatus& status) {
    _greeting = _greeting || !_survivors; // le journal déjà écrit suit, dans le même lot
    _survivors = status;
    emit_signal("survivors_changed", status.awakening);
}

void OdysseeSession::operator()(const net::JournalEntry& entry) {
    _journal.add(entry);
    // À la connexion, tout le journal revient : rien à montrer. Ensuite, chaque lecture s'affiche.
    emit_signal("clue_read", static_cast<int>(entry.clue), !_greeting);
}

void OdysseeSession::operator()(const net::ClueLocked& locked) {
    emit_signal("clue_locked", static_cast<int>(locked.clue), static_cast<int>(locked.owner));
}

void OdysseeSession::operator()(const net::MapChunks& chunks) {
    _map.apply(chunks);
    emit_signal("map_changed");
}

void OdysseeSession::operator()(const net::ResourceStruck& struck) {
    emit_signal("resource_struck", static_cast<int>(struck.resource), static_cast<int>(struck.player));
}

void OdysseeSession::operator()(const net::PlayerLook& look) {
    _looks[look.player] = look; // look.player < kMaxPlayers : vérifié au décodage
    emit_signal("player_look_changed", static_cast<int>(look.player));
}

void OdysseeSession::operator()(const net::BossStatus& status) {
    emit_signal("boss_status", static_cast<int>(status.boss), static_cast<int>(status.health),
                static_cast<int>(status.maxHealth));
}

void OdysseeSession::operator()(const net::BossHit& hit) {
    emit_signal("boss_hit", static_cast<int>(hit.boss), static_cast<int>(hit.player),
                static_cast<int>(hit.kind), static_cast<int>(hit.damage));
}

void OdysseeSession::operator()(const net::AnimalHit& hit) {
    emit_signal("animal_hit", static_cast<int>(hit.animal), static_cast<int>(hit.player),
                static_cast<int>(hit.kind), static_cast<int>(hit.damage));
}

void OdysseeSession::operator()(const net::PlayerHurt& hurt) {
    emit_signal("player_hurt", static_cast<int>(hurt.damage), units::headingToGodot(hurt.from));
}

void OdysseeSession::operator()(const net::WeaponFired& fired) {
    const data::Catalog* items = _catalog.is_valid() ? _catalog->items() : nullptr;
    const data::ItemDef* item = items ? items->item(data::ItemId{fired.item}) : nullptr;
    emit_signal("weapon_fired", static_cast<int>(fired.player), item ? toGodot(item->key) : String());
}

void OdysseeSession::operator()(const net::ChestContents& contents) {
    _chest = contents;
    emit_signal("chest_changed");
}

void OdysseeSession::operator()(const net::StationNotice& notice) {
    const auto kind = data::stationKindFrom(notice.kind);
    const std::string key(kind ? data::stationItemKey(*kind) : std::string_view{});
    emit_signal("station_changed", toGodot(key), static_cast<int>(notice.outcome));
}

void OdysseeSession::operator()(const net::PlayerCrafting& craft) {
    const float seconds = static_cast<float>(craft.ticks) / static_cast<float>(kTickRate);
    emit_signal("player_crafting", static_cast<int>(craft.player), recipeKey(craft.recipe), seconds);
}

void OdysseeSession::operator()(const net::WeaponReload& reload) {
    const data::Catalog* items = _catalog.is_valid() ? _catalog->items() : nullptr;
    const data::ItemDef* item = items ? items->item(data::ItemId{reload.item}) : nullptr;
    const float seconds = static_cast<float>(reload.ticks) / static_cast<float>(kTickRate);
    emit_signal("weapon_reloading", static_cast<int>(reload.player), item ? toGodot(item->key) : String(), seconds);
}

void OdysseeSession::operator()(const net::WorldSky& sky) {
    _sky = sky;
    emit_signal("sky_changed", sky.leap);
}

void OdysseeSession::operator()(const net::SurvivalNote& note) {
    _notes.push_back(note);
    emit_signal("note_written", static_cast<int>(note.kind), static_cast<int>(note.subject), note.fresh);
}

void OdysseeSession::operator()(const net::ArenaState& arena) {
    _connection->setArena(arena);
    constexpr auto kUnits = static_cast<float>(net::kPositionUnitsPerMeter);
    Dictionary shown;
    shown["species"] = static_cast<int>(arena.species);
    shown["closed"] = arena.closed;
    shown["center"] = units::toGodot(arena.center);
    shown["heading"] = units::headingToGodot(arena.yaw);
    shown["half_length"] = static_cast<float>(arena.halfLength) / kUnits;
    shown["half_width"] = static_cast<float>(arena.halfWidth) / kUnits;
    emit_signal("arena_changed", shown);
}

void OdysseeSession::operator()(const net::QuestState& state) {
    _quest.apply(state);
    _connection->setMilestones(quest::Milestones{state.done});
    const bool fresh = state.news != net::kNoMilestone;
    const String news = fresh ? toGodot(quest::keyOf(static_cast<quest::Milestone>(state.news))) : String();
    emit_signal("quest_changed", news, static_cast<int>(state.player));
}

void OdysseeSession::operator()(const net::RelicState& relic) {
    _quest.apply(relic);
    emit_signal("relic_changed", toGodot(quest::mechanismAt(relic.mechanism)->id), relic.lying);
}

void OdysseeSession::operator()(const net::RideStarted& ride) {
    emit_signal("ride_started", static_cast<int>(ride.mechanism), static_cast<float>(quest::kRideTicks) / static_cast<float>(kTickRate));
}

void OdysseeSession::operator()(const net::CodeRefused& refusal) {
    emit_signal("code_refused", static_cast<int>(refusal.mechanism));
}

void OdysseeSession::request_enter_code(int rank, int code) {
    const quest::Mechanism* keypad = rank >= 0 ? quest::mechanismAt(static_cast<std::size_t>(rank)) : nullptr;
    const bool typed = keypad != nullptr && keypad->kind == quest::MechanismKind::Keypad && code >= 0 && code <= quest::kMaxCode;
    if (_connection.is_valid() && typed) {
        _connection->sendEvent(net::EnterCode{static_cast<std::uint8_t>(rank), static_cast<std::uint16_t>(code)});
    }
}

void OdysseeSession::request_use_mechanism(int rank) {
    if (_connection.is_valid() && rank >= 0 && quest::mechanismAt(static_cast<std::size_t>(rank)) != nullptr) {
        _connection->sendEvent(net::UseMechanism{static_cast<std::uint8_t>(rank)});
    }
}

Dictionary OdysseeSession::get_player_look(int player) const {
    Dictionary shown;
    if (player < 0 || player >= static_cast<int>(kMaxPlayers) || !_looks[static_cast<std::size_t>(player)]) {
        return shown;
    }
    const net::PlayerLook& look = *_looks[static_cast<std::size_t>(player)];
    const data::Catalog* items = _catalog.is_valid() ? _catalog->items() : nullptr;
    const data::ItemDef* item = items && look.held != net::kEmptyHands ? items->item(data::ItemId{look.held}) : nullptr;
    shown["name"] = toGodot(look.name);
    shown["masked"] = look.masked;
    shown["survivor"] = look.survivor == net::kNoSurvivor ? -1 : static_cast<int>(look.survivor);
    shown["item"] = item ? toGodot(item->key) : String();
    shown["item_model"] = item ? toGodot(item->model) : String();
    return shown;
}

String OdysseeSession::recipeKey(std::uint16_t recipe) const {
    const data::Catalog* items = _catalog.is_valid() ? _catalog->items() : nullptr;
    if (!items || recipe >= items->recipes().size()) {
        return {};
    }
    return toGodot(items->recipes()[recipe].key);
}

Array OdysseeSession::get_inventory() const {
    return _inventory ? describeSlots(_inventory->slots) : Array();
}

Array OdysseeSession::get_chest() const {
    return describeSlots(_chest.slots);
}

Array OdysseeSession::describeSlots(std::span<const net::InventorySlot> cells) const {
    Array slots;
    const data::Catalog* items = _catalog.is_valid() ? _catalog->items() : nullptr;
    for (const net::InventorySlot& cell : cells) {
        const data::ItemDef* item = items && cell.count > 0 ? items->item(data::ItemId{cell.item}) : nullptr;
        Dictionary shown = item ? describeItem(*item, *items) : Dictionary();
        shown["count"] = static_cast<int>(cell.count);
        slots.push_back(shown);
    }
    return slots;
}

void OdysseeSession::request_move_item(int from, int to) {
    const int count = static_cast<int>(net::kInventorySlots);
    if (_connection.is_valid() && from >= 0 && to >= 0 && from < count && to < count) {
        _connection->sendEvent(net::MoveItem{static_cast<std::uint8_t>(from), static_cast<std::uint8_t>(to)});
    }
}

void OdysseeSession::request_use_station(int entity) {
    if (_connection.is_valid() && entity >= 0 && entity <= 0xFFFF) {
        _connection->sendEvent(net::UseStation{static_cast<std::uint16_t>(entity)});
    }
}

void OdysseeSession::request_move_chest_item(int from, int to) {
    const int count = static_cast<int>(net::kInventorySlots + _chest.slots.size());
    if (_connection.is_valid() && from >= 0 && to >= 0 && from < count && to < count) {
        _connection->sendEvent(net::MoveChestItem{static_cast<std::uint8_t>(from), static_cast<std::uint8_t>(to)});
    }
}

void OdysseeSession::request_craft(const String& key) {
    const data::Catalog* items = _catalog.is_valid() ? _catalog->items() : nullptr;
    if (_connection.is_null() || !items) {
        return;
    }
    const auto recipes = items->recipes();
    for (std::size_t index = 0; index < recipes.size(); ++index) {
        if (toGodot(recipes[index].key) == key) {
            _connection->sendEvent(net::CraftRequest{static_cast<std::uint16_t>(index)});
            return;
        }
    }
}

Array OdysseeSession::get_survivors() const {
    Array survivors;
    const data::StoryCatalog* story = _catalog.is_valid() ? _catalog->story() : nullptr;
    if (!story) {
        return survivors;
    }
    for (const data::SurvivorDef& def : story->survivors()) {
        Dictionary shown = describeSurvivor(def);
        // Le sien ne compte pas comme pris (reconnexion : on retrouve son survivant).
        const bool taken = _survivors && (_survivors->taken & (1U << def.id.value)) != 0;
        shown["taken"] = taken && _survivors->yours != def.id.value;
        survivors.push_back(shown);
    }
    return survivors;
}

int OdysseeSession::get_my_survivor() const {
    return _survivors && _survivors->yours != net::kNoSurvivor ? _survivors->yours : -1;
}

void OdysseeSession::request_choose_survivor(int index) {
    if (_connection.is_valid() && index >= 0 && index < static_cast<int>(data::kMaxSurvivors)) {
        _connection->sendEvent(net::ChooseSurvivor{static_cast<std::uint8_t>(index)});
    }
}

Array OdysseeSession::get_journal() const {
    Array entries;
    for (const net::JournalEntry& entry : _journal.entries()) {
        Dictionary shown;
        shown["clue"] = static_cast<int>(entry.clue);
        shown["generic"] = entry.version == net::ClueVersion::Generic;
        shown["finder"] = entry.finder == net::kNoSurvivor ? -1 : static_cast<int>(entry.finder);
        entries.push_back(shown);
    }
    return entries;
}

Array OdysseeSession::get_understood_steps() const {
    Array steps;
    const data::StoryCatalog* story = _catalog.is_valid() ? _catalog->story() : nullptr;
    if (story) {
        for (const std::uint8_t step : _journal.understoodSteps(*story)) {
            steps.push_back(static_cast<int>(step));
        }
    }
    return steps;
}

::godot::PackedStringArray OdysseeSession::get_memories() const {
    ::godot::PackedStringArray found;
    const data::StoryCatalog* story = _catalog.is_valid() ? _catalog->story() : nullptr;
    const int self = get_my_survivor();
    if (story) {
        const auto who = self >= 0 ? std::optional(data::SurvivorId{static_cast<std::uint8_t>(self)}) : std::nullopt;
        for (const std::string& memory : _journal.memories(*story, who)) {
            found.push_back(toGodot(memory));
        }
    }
    return found;
}

Array OdysseeSession::get_notes() const {
    Array notes;
    for (const net::SurvivalNote& note : _notes) {
        Dictionary shown;
        shown["kind"] = static_cast<int>(note.kind);
        shown["subject"] = static_cast<int>(note.subject);
        notes.push_back(shown);
    }
    return notes;
}

Dictionary OdysseeSession::get_sky() const {
    Dictionary shown;
    if (_sky) {
        shown["hour"] = static_cast<float>(_sky->tick) / static_cast<float>(sim::kTicksPerHour);
        shown["day"] = static_cast<int>(_sky->day);
        shown["weather"] = static_cast<int>(_sky->weather);
    }
    return shown;
}

float OdysseeSession::get_hours_per_second() {
    return static_cast<float>(kTickRate) / static_cast<float>(sim::kTicksPerHour);
}

Array OdysseeSession::get_map_chunks(bool shared) const {
    Array chunks;
    for (const net::MapChunk& chunk : shared ? _map.shared() : _map.pending()) {
        chunks.push_back(::godot::Vector2i(chunk.x, chunk.y));
    }
    return chunks;
}

int OdysseeSession::get_map_chunk_meters() {
    return net::kMapChunkMeters;
}

void OdysseeSession::_bind_methods() {
    ClassDB::bind_method(D_METHOD("get_player_look", "player"), &OdysseeSession::get_player_look);
    ClassDB::bind_method(D_METHOD("setup", "connection", "catalog"), &OdysseeSession::setup);
    ClassDB::bind_method(D_METHOD("poll"), &OdysseeSession::poll);
    ClassDB::bind_method(D_METHOD("get_inventory"), &OdysseeSession::get_inventory);
    ClassDB::bind_method(D_METHOD("request_move_item", "from", "to"), &OdysseeSession::request_move_item);
    ClassDB::bind_method(D_METHOD("get_chest"), &OdysseeSession::get_chest);
    ClassDB::bind_method(D_METHOD("request_use_station", "entity"), &OdysseeSession::request_use_station);
    ClassDB::bind_method(D_METHOD("request_move_chest_item", "from", "to"), &OdysseeSession::request_move_chest_item);
    ClassDB::bind_method(D_METHOD("request_craft", "recipe_key"), &OdysseeSession::request_craft);
    ClassDB::bind_method(D_METHOD("get_survivors"), &OdysseeSession::get_survivors);
    ClassDB::bind_method(D_METHOD("get_my_survivor"), &OdysseeSession::get_my_survivor);
    ClassDB::bind_method(D_METHOD("knows_survivors"), &OdysseeSession::knows_survivors);
    ClassDB::bind_method(D_METHOD("request_choose_survivor", "index"), &OdysseeSession::request_choose_survivor);
    ClassDB::bind_method(D_METHOD("get_journal"), &OdysseeSession::get_journal);
    ClassDB::bind_method(D_METHOD("get_understood_steps"), &OdysseeSession::get_understood_steps);
    ClassDB::bind_method(D_METHOD("get_memories"), &OdysseeSession::get_memories);
    ClassDB::bind_method(D_METHOD("get_notes"), &OdysseeSession::get_notes);
    ClassDB::bind_method(D_METHOD("get_milestones"), &OdysseeSession::get_milestones);
    ClassDB::bind_method(D_METHOD("get_mechanisms"), &OdysseeSession::get_mechanisms);
    ClassDB::bind_method(D_METHOD("request_use_mechanism", "rank"), &OdysseeSession::request_use_mechanism);
    ClassDB::bind_method(D_METHOD("request_enter_code", "rank", "code"), &OdysseeSession::request_enter_code);
    ClassDB::bind_method(D_METHOD("get_sky"), &OdysseeSession::get_sky);
    ClassDB::bind_static_method("OdysseeSession", D_METHOD("get_hours_per_second"),
                                &OdysseeSession::get_hours_per_second);
    ClassDB::bind_method(D_METHOD("get_map_chunks", "shared"), &OdysseeSession::get_map_chunks);
    ClassDB::bind_static_method("OdysseeSession", D_METHOD("get_map_chunk_meters"),
                                &OdysseeSession::get_map_chunk_meters);

    BIND_ENUM_CONSTANT(CRAFT_STARTED);
    BIND_ENUM_CONSTANT(CRAFT_DONE);
    BIND_ENUM_CONSTANT(CRAFT_BUSY);
    BIND_ENUM_CONSTANT(CRAFT_NEED_STATION);
    BIND_ENUM_CONSTANT(CRAFT_MISSING_INGREDIENTS);
    BIND_ENUM_CONSTANT(CRAFT_UNKNOWN_RECIPE);
    BIND_ENUM_CONSTANT(STATION_PLACED);
    BIND_ENUM_CONSTANT(STATION_PICKED_UP);
    BIND_ENUM_CONSTANT(STATION_NO_SPOT);
    BIND_ENUM_CONSTANT(STATION_TOO_MANY);
    BIND_ENUM_CONSTANT(STATION_NOT_EMPTY);
    BIND_ENUM_CONSTANT(STATION_BAG_FULL);
    BIND_ENUM_CONSTANT(STATION_REST_SET);
    BIND_ENUM_CONSTANT(STATION_WAITING);
    BIND_ENUM_CONSTANT(STATION_SLEPT);
    BIND_ENUM_CONSTANT(WEATHER_CLEAR);
    BIND_ENUM_CONSTANT(WEATHER_CLOUDY);
    BIND_ENUM_CONSTANT(WEATHER_RAIN);
    BIND_ENUM_CONSTANT(WEATHER_STORM);
    BIND_ENUM_CONSTANT(WEATHER_FOG);
    BIND_ENUM_CONSTANT(NOTE_HARVESTED);
    BIND_ENUM_CONSTANT(NOTE_CRAFTED);
    BIND_ENUM_CONSTANT(NOTE_CONSUMED);
    BIND_ENUM_CONSTANT(NOTE_HUNTED);

    using ::godot::MethodInfo;
    using ::godot::PropertyInfo;
    using ::godot::Variant;
    ADD_SIGNAL(MethodInfo("inventory_changed"));
    ADD_SIGNAL(MethodInfo("chest_changed"));
    ADD_SIGNAL(MethodInfo("player_crafting", PropertyInfo(Variant::INT, "player"),
                          PropertyInfo(Variant::STRING, "recipe_key"), PropertyInfo(Variant::FLOAT, "seconds")));
    ADD_SIGNAL(MethodInfo("station_changed", PropertyInfo(Variant::STRING, "item"), PropertyInfo(Variant::INT, "outcome")));
    ADD_SIGNAL(MethodInfo("craft_changed", PropertyInfo(Variant::STRING, "recipe_key"),
                          PropertyInfo(Variant::INT, "outcome"), PropertyInfo(Variant::FLOAT, "seconds")));
    ADD_SIGNAL(MethodInfo("player_died", PropertyInfo(Variant::BOOL, "left_bag")));
    ADD_SIGNAL(MethodInfo("survivors_changed", PropertyInfo(Variant::BOOL, "awakening")));
    ADD_SIGNAL(MethodInfo("clue_read", PropertyInfo(Variant::INT, "clue"), PropertyInfo(Variant::BOOL, "fresh")));
    ADD_SIGNAL(MethodInfo("clue_locked", PropertyInfo(Variant::INT, "clue"), PropertyInfo(Variant::INT, "owner")));
    ADD_SIGNAL(MethodInfo("map_changed"));
    ADD_SIGNAL(MethodInfo("arena_changed", PropertyInfo(Variant::DICTIONARY, "arena")));
    ADD_SIGNAL(MethodInfo("quest_changed", PropertyInfo(Variant::STRING, "news"), PropertyInfo(Variant::INT, "player")));
    ADD_SIGNAL(MethodInfo("code_refused", PropertyInfo(Variant::INT, "mechanism")));
    ADD_SIGNAL(MethodInfo("ride_started", PropertyInfo(Variant::INT, "mechanism"), PropertyInfo(Variant::FLOAT, "seconds")));
    ADD_SIGNAL(MethodInfo("relic_changed", PropertyInfo(Variant::STRING, "id"), PropertyInfo(Variant::BOOL, "lying")));
    ADD_SIGNAL(MethodInfo("sky_changed", PropertyInfo(Variant::BOOL, "leap")));
    ADD_SIGNAL(MethodInfo("note_written", PropertyInfo(Variant::INT, "kind"), PropertyInfo(Variant::INT, "subject"),
                          PropertyInfo(Variant::BOOL, "fresh")));
    ADD_SIGNAL(MethodInfo("boss_status", PropertyInfo(Variant::INT, "boss"), PropertyInfo(Variant::INT, "health"),
                          PropertyInfo(Variant::INT, "max_health")));
    ADD_SIGNAL(MethodInfo("boss_hit", PropertyInfo(Variant::INT, "boss"), PropertyInfo(Variant::INT, "player"),
                          PropertyInfo(Variant::INT, "kind"), PropertyInfo(Variant::INT, "damage")));
    ADD_SIGNAL(MethodInfo("animal_hit", PropertyInfo(Variant::INT, "animal"), PropertyInfo(Variant::INT, "player"),
                          PropertyInfo(Variant::INT, "kind"), PropertyInfo(Variant::INT, "damage")));
    ADD_SIGNAL(MethodInfo("player_hurt", PropertyInfo(Variant::INT, "damage"), PropertyInfo(Variant::FLOAT, "from")));
    ADD_SIGNAL(MethodInfo("weapon_fired", PropertyInfo(Variant::INT, "player"), PropertyInfo(Variant::STRING, "item")));
    ADD_SIGNAL(MethodInfo("weapon_reloading", PropertyInfo(Variant::INT, "player"), PropertyInfo(Variant::STRING, "item"),
                          PropertyInfo(Variant::FLOAT, "seconds")));
    ADD_SIGNAL(MethodInfo("player_look_changed", PropertyInfo(Variant::INT, "player")));
    ADD_SIGNAL(MethodInfo("resource_struck", PropertyInfo(Variant::INT, "entity"), PropertyInfo(Variant::INT, "player")));
}

} // namespace odyssee::godot

#include "odyssee/net/GameEvents.hpp"

#include "odyssee/net/ByteBuffer.hpp"
#include "odyssee/quest/Mechanism.hpp"
#include "odyssee/sim/DayClock.hpp"

#include <utility>

namespace odyssee::net {

namespace {

void writeBody(ByteWriter& w, const InventoryContents& m) {
    for (const InventorySlot& slot : m.slots) {
        w.writeU16(slot.item);
        w.writeU16(slot.count);
    }
}

void writeBody(ByteWriter& w, const MoveItem& m) {
    w.writeU8(m.from);
    w.writeU8(m.to);
}

void writeBody(ByteWriter& w, const CraftRequest& m) {
    w.writeU16(m.recipe);
}

void writeBody(ByteWriter& w, const CraftStatus& m) {
    w.writeU16(m.recipe);
    w.writeU8(static_cast<std::uint8_t>(m.outcome));
    w.writeU16(m.ticks);
}

void writeBody(ByteWriter& w, const PlayerDied& m) {
    w.writeU16(m.bag);
}

void writeBody(ByteWriter& w, const ChooseSurvivor& m) {
    w.writeU8(m.survivor);
}

void writeBody(ByteWriter& w, const SurvivorStatus& m) {
    w.writeU8(m.yours);
    w.writeU8(m.taken);
    w.writeU8(m.awakening ? 1 : 0);
}

void writeBody(ByteWriter& w, const JournalEntry& m) {
    w.writeU16(m.clue);
    w.writeU8(static_cast<std::uint8_t>(m.version));
    w.writeU8(m.finder);
}

void writeBody(ByteWriter& w, const ClueLocked& m) {
    w.writeU16(m.clue);
    w.writeU8(m.owner);
}

void writeBody(ByteWriter& w, const ResourceStruck& m) {
    w.writeU16(m.resource);
    w.writeU8(m.player);
}

void writeBody(ByteWriter& w, const PlayerLook& m) {
    w.writeU8(m.player);
    w.writeU8(m.survivor);
    w.writeU16(m.held);
    w.writeU8(m.masked ? 1 : 0);
    w.writeString(m.name);
}

void writeBody(ByteWriter& w, const BossStatus& m) {
    w.writeU16(m.boss);
    w.writeU16(m.health);
    w.writeU16(m.maxHealth);
}

void writeBody(ByteWriter& w, const BossHit& m) {
    w.writeU16(m.boss);
    w.writeU8(m.player);
    w.writeU8(static_cast<std::uint8_t>(m.kind));
    w.writeU16(m.damage);
}

void writeBody(ByteWriter& w, const ArenaState& m) {
    w.writeU8(m.species);
    w.writeU8(m.closed ? 1 : 0);
    for (const std::int32_t axis : m.center) {
        w.writeI32(axis);
    }
    w.writeU16(m.yaw);
    w.writeU16(m.halfLength);
    w.writeU16(m.halfWidth);
    w.writeU16(m.height);
}

void writeBody(ByteWriter& w, const QuestState& m) {
    w.writeU16(m.done);
    w.writeU8(m.news);
    w.writeU8(m.player);
}

void writeBody(ByteWriter& w, const RelicState& m) {
    w.writeU8(m.mechanism);
    w.writeU8(m.lying ? 1 : 0);
    for (const std::int32_t axis : m.position) {
        w.writeI32(axis);
    }
}

void writeBody(ByteWriter& w, const UseMechanism& m) {
    w.writeU8(m.mechanism);
}

void writeBody(ByteWriter& w, const RideStarted& m) {
    w.writeU8(m.mechanism);
}

void writeBody(ByteWriter& w, const EnterCode& m) {
    w.writeU8(m.mechanism);
    w.writeU16(m.code);
}

void writeBody(ByteWriter& w, const CodeRefused& m) {
    w.writeU8(m.mechanism);
}

void writeBody(ByteWriter& w, const PlayerHurt& m) {
    w.writeU8(m.damage);
    w.writeU16(m.from);
}

void writeBody(ByteWriter& w, const WeaponFired& m) {
    w.writeU8(m.player);
    w.writeU16(m.item);
}

void writeBody(ByteWriter& w, const UseStation& m) {
    w.writeU16(m.station);
}

void writeBody(ByteWriter& w, const MoveChestItem& m) {
    w.writeU8(m.from);
    w.writeU8(m.to);
}

void writeBody(ByteWriter& w, const ChestContents& m) {
    w.writeU16(m.station);
    w.writeU8(static_cast<std::uint8_t>(m.slots.size()));
    for (const InventorySlot& slot : m.slots) {
        w.writeU16(slot.item);
        w.writeU16(slot.count);
    }
}

void writeBody(ByteWriter& w, const StationNotice& m) {
    w.writeU8(m.kind);
    w.writeU8(static_cast<std::uint8_t>(m.outcome));
}

void writeBody(ByteWriter& w, const PlayerCrafting& m) {
    w.writeU8(m.player);
    w.writeU16(m.recipe);
    w.writeU16(m.ticks);
}

void writeBody(ByteWriter& w, const AnimalHit& m) {
    w.writeU16(m.animal);
    w.writeU8(m.player);
    w.writeU8(static_cast<std::uint8_t>(m.kind));
    w.writeU16(m.damage);
}

void writeBody(ByteWriter& w, const WorldSky& m) {
    w.writeU16(m.tick);
    w.writeU16(m.day);
    w.writeU8(static_cast<std::uint8_t>(m.weather));
    w.writeU8(m.leap ? 1 : 0);
}

void writeBody(ByteWriter& w, const SurvivalNote& m) {
    w.writeU8(static_cast<std::uint8_t>(m.kind));
    w.writeU16(m.subject);
    w.writeU8(m.fresh ? 1 : 0);
}

void writeBody(ByteWriter& w, const WeaponReload& m) {
    w.writeU8(m.player);
    w.writeU16(m.item);
    w.writeU16(m.ticks);
}

void writeBody(ByteWriter& w, const MapChunks& m) {
    w.writeU8(static_cast<std::uint8_t>(m.layer));
    w.writeU8(m.reset ? 1 : 0);
    w.writeU8(static_cast<std::uint8_t>(m.chunks.size()));
    for (const MapChunk& chunk : m.chunks) {
        w.writeI16(chunk.x);
        w.writeI16(chunk.y);
    }
}

/// Le type d'un événement : son rang dans le variant + 1 (même ordre que GameEventType).
GameEventType typeOf(const GameEvent& message) {
    return static_cast<GameEventType>(message.index() + 1);
}

std::optional<InventorySlot> readSlot(ByteReader& r) {
    const auto item = r.readU16();
    const auto count = r.readU16();
    if (!item || !count || (*count == 0 && *item != 0)) {
        return std::nullopt; // case vide : objet à 0 aussi (une seule écriture possible)
    }
    return InventorySlot{*item, *count};
}

std::optional<GameEvent> readInventory(ByteReader& r) {
    InventoryContents contents;
    for (InventorySlot& slot : contents.slots) {
        const auto read = readSlot(r);
        if (!read) {
            return std::nullopt;
        }
        slot = *read;
    }
    return contents;
}

std::optional<GameEvent> readMove(ByteReader& r) {
    const auto from = r.readU8();
    const auto to = r.readU8();
    if (!from || !to || *from >= kInventorySlots || *to >= kInventorySlots) {
        return std::nullopt;
    }
    return MoveItem{*from, *to};
}

std::optional<GameEvent> readCraftRequest(ByteReader& r) {
    const auto recipe = r.readU16();
    if (!recipe) {
        return std::nullopt;
    }
    return CraftRequest{*recipe};
}

std::optional<GameEvent> readCraftStatus(ByteReader& r) {
    const auto recipe = r.readU16();
    const auto outcome = r.readU8();
    const auto ticks = r.readU16();
    const bool known = outcome && *outcome >= 1 && *outcome <= 6;
    if (!recipe || !known || !ticks) {
        return std::nullopt;
    }
    return CraftStatus{*recipe, static_cast<CraftOutcome>(*outcome), *ticks};
}

std::optional<GameEvent> readPlayerDied(ByteReader& r) {
    const auto bag = r.readU16();
    if (!bag) {
        return std::nullopt;
    }
    return PlayerDied{*bag};
}

std::optional<GameEvent> readChooseSurvivor(ByteReader& r) {
    const auto survivor = r.readU8();
    if (!survivor || *survivor == kNoSurvivor) {
        return std::nullopt;
    }
    return ChooseSurvivor{*survivor};
}

std::optional<GameEvent> readSurvivorStatus(ByteReader& r) {
    const auto yours = r.readU8();
    const auto taken = r.readU8();
    const auto awakening = r.readU8();
    if (!yours || !taken || !awakening || *awakening > 1) {
        return std::nullopt;
    }
    return SurvivorStatus{*yours, *taken, *awakening == 1};
}

std::optional<GameEvent> readJournalEntry(ByteReader& r) {
    const auto clue = r.readU16();
    const auto version = r.readU8();
    const auto finder = r.readU8();
    const bool known = version && (*version == static_cast<std::uint8_t>(ClueVersion::Full) ||
                                   *version == static_cast<std::uint8_t>(ClueVersion::Generic));
    if (!clue || !known || !finder) {
        return std::nullopt;
    }
    return JournalEntry{*clue, static_cast<ClueVersion>(*version), *finder};
}

std::optional<GameEvent> readClueLocked(ByteReader& r) {
    const auto clue = r.readU16();
    const auto owner = r.readU8();
    if (!clue || !owner) {
        return std::nullopt;
    }
    return ClueLocked{*clue, *owner};
}

std::optional<GameEvent> readResourceStruck(ByteReader& r) {
    const auto resource = r.readU16();
    const auto player = r.readU8();
    if (!resource || !player || *player >= kMaxPlayers) {
        return std::nullopt;
    }
    return ResourceStruck{*resource, *player};
}

std::optional<GameEvent> readPlayerLook(ByteReader& r) {
    const auto player = r.readU8();
    const auto survivor = r.readU8();
    const auto held = r.readU16();
    const auto masked = r.readU8();
    auto name = r.readString(kMaxPlayerNameLength);
    if (!player || !survivor || !held || !masked || *masked > 1 || !name ||
        *player >= kMaxPlayers) {
        return std::nullopt;
    }
    return PlayerLook{*player, *survivor, *held, *masked == 1, std::move(*name)};
}

std::optional<GameEvent> readBossStatus(ByteReader& r) {
    const auto boss = r.readU16();
    const auto health = r.readU16();
    const auto maxHealth = r.readU16();
    if (!boss || !health || !maxHealth || *health > *maxHealth) {
        return std::nullopt;
    }
    return BossStatus{*boss, *health, *maxHealth};
}

std::optional<GameEvent> readBossHit(ByteReader& r) {
    const auto boss = r.readU16();
    const auto player = r.readU8();
    const auto kind = r.readU8();
    const auto damage = r.readU16();
    const bool known = kind && *kind >= static_cast<std::uint8_t>(BossHitKind::Armor) &&
                       *kind <= static_cast<std::uint8_t>(BossHitKind::Shield);
    if (!boss || !player || *player >= kMaxPlayers || !known || !damage) {
        return std::nullopt;
    }
    return BossHit{*boss, *player, static_cast<BossHitKind>(*kind), *damage};
}

std::optional<GameEvent> readArenaState(ByteReader& r) {
    const auto species = r.readU8();
    const auto closed = r.readU8();
    const auto x = r.readI32();
    const auto y = r.readI32();
    const auto z = r.readI32();
    const auto yaw = r.readU16();
    const auto halfLength = r.readU16();
    const auto halfWidth = r.readU16();
    const auto height = r.readU16();
    if (!species || *species > kMaxBossSpecies || !closed || *closed > 1 || !x || !y || !z || !yaw ||
        !halfLength || !halfWidth || !height) {
        return std::nullopt;
    }
    return ArenaState{*species, *closed == 1, {*x, *y, *z}, *yaw, *halfLength, *halfWidth, *height};
}

std::optional<GameEvent> readQuestState(ByteReader& r) {
    const auto done = r.readU16();
    const auto news = r.readU8();
    const auto player = r.readU8();
    const bool known = news && (*news == kNoMilestone || *news < quest::kMilestoneCount);
    if (!done || !known || !player || *player >= kMaxPlayers) {
        return std::nullopt;
    }
    return QuestState{quest::Milestones(*done).bits(), *news, *player};
}

std::optional<GameEvent> readRelicState(ByteReader& r) {
    const auto mechanism = r.readU8();
    const auto lying = r.readU8();
    const auto x = r.readI32();
    const auto y = r.readI32();
    const auto z = r.readI32();
    if (!mechanism || quest::mechanismAt(*mechanism) == nullptr || !lying || *lying > 1 || !x || !y || !z) {
        return std::nullopt;
    }
    return RelicState{*mechanism, *lying == 1, {*x, *y, *z}};
}

std::optional<GameEvent> readUseMechanism(ByteReader& r) {
    const auto mechanism = r.readU8();
    if (!mechanism || quest::mechanismAt(*mechanism) == nullptr) {
        return std::nullopt;
    }
    return UseMechanism{*mechanism};
}

/// Le rang d'un mécanisme de cette sorte.
std::optional<std::uint8_t> readRankOf(ByteReader& r, quest::MechanismKind kind) {
    const auto rank = r.readU8();
    const quest::Mechanism* found = rank ? quest::mechanismAt(*rank) : nullptr;
    return found != nullptr && found->kind == kind ? rank : std::nullopt;
}

std::optional<GameEvent> readRideStarted(ByteReader& r) {
    const auto rank = readRankOf(r, quest::MechanismKind::Ride);
    return rank ? std::optional<GameEvent>(RideStarted{*rank}) : std::nullopt;
}

std::optional<GameEvent> readEnterCode(ByteReader& r) {
    const auto rank = readRankOf(r, quest::MechanismKind::Keypad);
    const auto code = r.readU16();
    if (!rank || !code || *code > quest::kMaxCode) {
        return std::nullopt;
    }
    return EnterCode{*rank, *code};
}

std::optional<GameEvent> readCodeRefused(ByteReader& r) {
    const auto rank = readRankOf(r, quest::MechanismKind::Keypad);
    return rank ? std::optional<GameEvent>(CodeRefused{*rank}) : std::nullopt;
}

std::optional<GameEvent> readPlayerHurt(ByteReader& r) {
    const auto damage = r.readU8();
    const auto from = r.readU16();
    if (!damage || !from) {
        return std::nullopt;
    }
    return PlayerHurt{*damage, *from};
}

std::optional<GameEvent> readWeaponFired(ByteReader& r) {
    const auto player = r.readU8();
    const auto item = r.readU16();
    if (!player || !item || *player >= kMaxPlayers) {
        return std::nullopt;
    }
    return WeaponFired{*player, *item};
}

std::optional<GameEvent> readUseStation(ByteReader& r) {
    const auto station = r.readU16();
    return station ? std::optional<GameEvent>(UseStation{*station}) : std::nullopt;
}

std::optional<GameEvent> readMoveChestItem(ByteReader& r) {
    constexpr std::size_t kSlots = kInventorySlots + kMaxChestEventSlots;
    const auto from = r.readU8();
    const auto to = r.readU8();
    if (!from || !to || *from >= kSlots || *to >= kSlots) {
        return std::nullopt;
    }
    return MoveChestItem{*from, *to};
}

std::optional<GameEvent> readChestContents(ByteReader& r) {
    const auto station = r.readU16();
    const auto count = r.readU8();
    if (!station || !count || *count > kMaxChestEventSlots || (*station == 0) != (*count == 0)) {
        return std::nullopt;
    }
    ChestContents contents{*station, {}};
    for (std::uint8_t i = 0; i < *count; ++i) {
        const auto slot = readSlot(r);
        if (!slot) {
            return std::nullopt;
        }
        contents.slots.push_back(*slot);
    }
    return contents;
}

std::optional<GameEvent> readStationNotice(ByteReader& r) {
    const auto kind = r.readU8();
    const auto outcome = r.readU8();
    const bool known = outcome && *outcome >= static_cast<std::uint8_t>(StationOutcome::Placed) &&
                       *outcome <= static_cast<std::uint8_t>(StationOutcome::Slept);
    if (!kind || !known) {
        return std::nullopt;
    }
    return StationNotice{*kind, static_cast<StationOutcome>(*outcome)};
}

std::optional<GameEvent> readPlayerCrafting(ByteReader& r) {
    const auto player = r.readU8();
    const auto recipe = r.readU16();
    const auto ticks = r.readU16();
    if (!player || *player >= kMaxPlayers || !recipe || !ticks) {
        return std::nullopt;
    }
    return PlayerCrafting{*player, *recipe, *ticks};
}

std::optional<GameEvent> readAnimalHit(ByteReader& r) {
    const auto animal = r.readU16();
    const auto player = r.readU8();
    const auto kind = r.readU8();
    const auto damage = r.readU16();
    const bool known = kind && *kind >= static_cast<std::uint8_t>(AnimalHitKind::Wound) &&
                       *kind <= static_cast<std::uint8_t>(AnimalHitKind::Carve);
    if (!animal || !player || *player >= kMaxPlayers || !known || !damage) {
        return std::nullopt;
    }
    return AnimalHit{*animal, *player, static_cast<AnimalHitKind>(*kind), *damage};
}

std::optional<GameEvent> readWeaponReload(ByteReader& r) {
    const auto player = r.readU8();
    const auto item = r.readU16();
    const auto ticks = r.readU16();
    if (!player || *player >= kMaxPlayers || !item || !ticks) {
        return std::nullopt;
    }
    return WeaponReload{*player, *item, *ticks};
}

std::optional<GameEvent> readWorldSky(ByteReader& r) {
    const auto tick = r.readU16();
    const auto day = r.readU16();
    const auto weather = r.readU8();
    const auto leap = r.readU8();
    if (!tick || *tick >= sim::kTicksPerDay || !day || !weather || *weather >= kWeatherCount ||
        !leap || *leap > 1) {
        return std::nullopt;
    }
    return WorldSky{*tick, *day, static_cast<Weather>(*weather), *leap == 1};
}

std::optional<GameEvent> readSurvivalNote(ByteReader& r) {
    const auto kind = r.readU8();
    const auto subject = r.readU16();
    const auto fresh = r.readU8();
    const bool known = kind && *kind >= static_cast<std::uint8_t>(NoteKind::Harvested) &&
                       *kind <= static_cast<std::uint8_t>(NoteKind::Hunted);
    if (!known || !subject || !fresh || *fresh > 1) {
        return std::nullopt;
    }
    return SurvivalNote{static_cast<NoteKind>(*kind), *subject, *fresh == 1};
}

std::optional<GameEvent> readMapChunks(ByteReader& r) {
    const auto layer = r.readU8();
    const auto reset = r.readU8();
    const auto count = r.readU8();
    const bool knownLayer = layer && (*layer == static_cast<std::uint8_t>(MapLayer::Shared) ||
                                      *layer == static_cast<std::uint8_t>(MapLayer::Pending));
    if (!knownLayer || !reset || *reset > 1 || !count || *count > kMaxMapChunksPerEvent) {
        return std::nullopt;
    }
    MapChunks message{static_cast<MapLayer>(*layer), *reset == 1, {}};
    for (std::uint8_t i = 0; i < *count; ++i) {
        const auto x = r.readI16();
        const auto y = r.readI16();
        if (!x || !y) {
            return std::nullopt;
        }
        message.chunks.push_back({*x, *y});
    }
    return message;
}

std::optional<GameEvent> readBody(GameEventType type, ByteReader& r) {
    switch (type) {
    case GameEventType::InventoryContents:
        return readInventory(r);
    case GameEventType::MoveItem:
        return readMove(r);
    case GameEventType::CraftRequest:
        return readCraftRequest(r);
    case GameEventType::CraftStatus:
        return readCraftStatus(r);
    case GameEventType::PlayerDied:
        return readPlayerDied(r);
    case GameEventType::ChooseSurvivor:
        return readChooseSurvivor(r);
    case GameEventType::SurvivorStatus:
        return readSurvivorStatus(r);
    case GameEventType::JournalEntry:
        return readJournalEntry(r);
    case GameEventType::ClueLocked:
        return readClueLocked(r);
    case GameEventType::MapChunks:
        return readMapChunks(r);
    case GameEventType::ResourceStruck:
        return readResourceStruck(r);
    case GameEventType::PlayerLook:
        return readPlayerLook(r);
    case GameEventType::BossStatus:
        return readBossStatus(r);
    case GameEventType::BossHit:
        return readBossHit(r);
    case GameEventType::PlayerHurt:
        return readPlayerHurt(r);
    case GameEventType::WeaponFired:
        return readWeaponFired(r);
    case GameEventType::UseStation:
        return readUseStation(r);
    case GameEventType::MoveChestItem:
        return readMoveChestItem(r);
    case GameEventType::ChestContents:
        return readChestContents(r);
    case GameEventType::StationNotice:
        return readStationNotice(r);
    case GameEventType::PlayerCrafting:
        return readPlayerCrafting(r);
    case GameEventType::WeaponReload:
        return readWeaponReload(r);
    case GameEventType::AnimalHit:
        return readAnimalHit(r);
    case GameEventType::WorldSky:
        return readWorldSky(r);
    case GameEventType::SurvivalNote:
        return readSurvivalNote(r);
    case GameEventType::ArenaState:
        return readArenaState(r);
    case GameEventType::QuestState:
        return readQuestState(r);
    case GameEventType::RelicState:
        return readRelicState(r);
    case GameEventType::UseMechanism:
        return readUseMechanism(r);
    case GameEventType::RideStarted:
        return readRideStarted(r);
    case GameEventType::EnterCode:
        return readEnterCode(r);
    case GameEventType::CodeRefused:
        return readCodeRefused(r);
    }
    return std::nullopt;
}

} // namespace

std::vector<std::byte> encodeGameEvent(const GameEvent& message) {
    ByteWriter w;
    w.writeU8(static_cast<std::uint8_t>(typeOf(message)));
    std::visit([&w](const auto& body) { writeBody(w, body); }, message);
    return {w.data().begin(), w.data().end()};
}

std::optional<GameEvent> decodeGameEvent(std::span<const std::byte> bytes) {
    ByteReader r(bytes);
    const auto type = r.readU8();
    if (!type) {
        return std::nullopt;
    }
    auto message = readBody(static_cast<GameEventType>(*type), r);
    if (!message || r.remaining() != 0) {
        return std::nullopt; // inconnu, invalide, ou octets en trop
    }
    return message;
}

} // namespace odyssee::net

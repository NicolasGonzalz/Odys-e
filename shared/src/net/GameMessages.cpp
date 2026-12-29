#include "odyssee/net/GameMessages.hpp"

#include "odyssee/core/Config.hpp"
#include "odyssee/net/ByteBuffer.hpp"
#include "odyssee/net/Quantize.hpp"

#include <algorithm>
#include <limits>

namespace odyssee::net {

static_assert(kFirstResourceEntity == kMaxPlayers,
              "les ressources sont numérotées juste après les joueurs");

namespace {

/// Drapeaux des besoins vitaux, sur un octet.
constexpr std::uint8_t kMaskedBit = 0x01;
constexpr std::uint8_t kShelteredBit = 0x02;

// --- Écriture ---------------------------------------------------------------------------------

void writeCommand(ByteWriter& w, const InputCommand& c) {
    w.writeI8(c.moveForward);
    w.writeI8(c.moveRight);
    w.writeU16(c.yaw);
    w.writeI16(c.pitch);
    w.writeU16(c.buttons);
    w.writeU8(c.heldSlot);
}

/// Au-delà de kMaxInputsPerBatch, seuls les inputs les plus récents partent.
void writeBody(ByteWriter& w, const InputBatch& batch) {
    const std::size_t count = std::min(batch.commands.size(), kMaxInputsPerBatch);
    const std::size_t skipped = batch.commands.size() - count;
    w.writeU32(batch.tickAt(skipped));
    w.writeU8(static_cast<std::uint8_t>(count));
    for (std::size_t i = skipped; i < batch.commands.size(); ++i) {
        writeCommand(w, batch.commands[i]);
    }
}

void writeEntity(ByteWriter& w, const EntityState& e) {
    w.writeU16(e.id);
    w.writeU8(static_cast<std::uint8_t>(e.kind));
    for (const std::int32_t coordinate : e.position) {
        w.writeI32(coordinate);
    }
    w.writeU16(e.yaw);
    w.writeU8(e.flags);
}

void writeVitals(ByteWriter& w, const OwnVitals& vitals) {
    for (const std::uint8_t share : {vitals.health, vitals.hunger, vitals.thirst, vitals.warmth,
                                     vitals.toxin, vitals.filter, vitals.gas}) {
        w.writeU8(share);
    }
    w.writeI8(vitals.temperature);
    w.writeU8(static_cast<std::uint8_t>((vitals.masked ? kMaskedBit : 0U) |
                                        (vitals.sheltered ? kShelteredBit : 0U)));
}

/// Au-delà de kMaxSnapshotEntities, les entités en trop ne partent pas (la zone d'intérêt doit
/// choisir avant : voir docs/NETWORK.md).
void writeBody(ByteWriter& w, const Snapshot& snapshot) {
    const std::size_t count = std::min(snapshot.entities.size(), kMaxSnapshotEntities);
    w.writeU32(snapshot.serverTick);
    w.writeU32(snapshot.lastProcessedInput);
    for (const std::int16_t component : snapshot.self.velocity) {
        w.writeI16(component);
    }
    w.writeU16(snapshot.self.stamina);
    writeVitals(w, snapshot.vitals);
    w.writeU8(static_cast<std::uint8_t>(count));
    for (std::size_t i = 0; i < count; ++i) {
        writeEntity(w, snapshot.entities[i]);
    }
}

// --- Lecture ----------------------------------------------------------------------------------

/// -128 n'est jamais produit par quantizeAxis : un input qui le contient est forgé.
std::optional<std::int8_t> readAxis(ByteReader& r) {
    const auto axis = r.readI8();
    if (!axis || *axis < -kMaxAxisUnits) {
        return std::nullopt;
    }
    return axis;
}

std::optional<InputCommand> readCommand(ByteReader& r) {
    const auto forward = readAxis(r);
    const auto right = readAxis(r);
    const auto yaw = r.readU16();
    const auto pitch = r.readI16();
    const auto buttons = r.readU16();
    const auto heldSlot = r.readU8();
    const bool valid = forward && right && yaw && pitch && *pitch >= -kMaxPitchUnits &&
                       buttons && (*buttons & ~kKnownInputButtons) == 0 && heldSlot &&
                       *heldSlot < kHotbarSlots;
    if (!valid) {
        return std::nullopt;
    }
    return InputCommand{*forward, *right, *yaw, *pitch, *buttons, *heldSlot};
}

std::optional<GameMessage> readInputs(ByteReader& r) {
    const auto firstTick = r.readU32();
    const auto count = r.readU8();
    if (!firstTick || *firstTick == 0 || !count || *count == 0 || *count > kMaxInputsPerBatch ||
        *firstTick > std::numeric_limits<Tick>::max() - static_cast<Tick>(*count - 1)) {
        return std::nullopt; // tick 0, vide, trop long, ou ticks qui dépasseraient 2^32
    }
    InputBatch batch{*firstTick, {}};
    for (std::uint8_t i = 0; i < *count; ++i) {
        const auto command = readCommand(r);
        if (!command) {
            return std::nullopt;
        }
        batch.commands.push_back(*command);
    }
    return batch;
}

std::optional<EntityState> readEntity(ByteReader& r) {
    const auto id = r.readU16();
    const auto kind = r.readU8();
    const auto x = r.readI32();
    const auto y = r.readI32();
    const auto z = r.readI32();
    const auto yaw = r.readU16();
    const auto flags = r.readU8();
    const bool knownKind = kind && *kind >= static_cast<std::uint8_t>(EntityKind::Player) &&
                           *kind <= static_cast<std::uint8_t>(EntityKind::Animal);
    if (!id || !knownKind || !x || !y || !z || !yaw || !flags) {
        return std::nullopt;
    }
    return EntityState{*id, static_cast<EntityKind>(*kind), {*x, *y, *z}, *yaw, *flags};
}

bool containsId(const std::vector<EntityState>& entities, EntityId id) {
    return std::any_of(entities.begin(), entities.end(),
                       [id](const EntityState& e) { return e.id == id; });
}

std::optional<OwnMotion> readOwnMotion(ByteReader& r) {
    const auto vx = r.readI16();
    const auto vy = r.readI16();
    const auto vz = r.readI16();
    const auto stamina = r.readU16();
    if (!vx || !vy || !vz || !stamina) {
        return std::nullopt;
    }
    return OwnMotion{{*vx, *vy, *vz}, *stamina};
}

/// Chaque part entre 0 et kMaxVital, et aucun drapeau inconnu : sinon, le paquet est invalide.
std::optional<OwnVitals> readOwnVitals(ByteReader& r) {
    OwnVitals vitals;
    for (std::uint8_t* share : {&vitals.health, &vitals.hunger, &vitals.thirst, &vitals.warmth,
                                &vitals.toxin, &vitals.filter, &vitals.gas}) {
        const auto value = r.readU8();
        if (!value || *value > kMaxVital) {
            return std::nullopt;
        }
        *share = *value;
    }
    const auto temperature = r.readI8();
    const auto flags = r.readU8();
    if (!temperature || !flags || (*flags & ~(kMaskedBit | kShelteredBit)) != 0) {
        return std::nullopt;
    }
    vitals.temperature = *temperature;
    vitals.masked = (*flags & kMaskedBit) != 0;
    vitals.sheltered = (*flags & kShelteredBit) != 0;
    return vitals;
}

std::optional<GameMessage> readSnapshot(ByteReader& r) {
    const auto serverTick = r.readU32();
    const auto lastInput = r.readU32();
    const auto self = readOwnMotion(r);
    const auto vitals = readOwnVitals(r);
    const auto count = r.readU8();
    if (!serverTick || !lastInput || !self || !vitals || !count ||
        *count > kMaxSnapshotEntities) {
        return std::nullopt;
    }
    Snapshot snapshot{*serverTick, *lastInput, {}, *self, *vitals};
    for (std::uint8_t i = 0; i < *count; ++i) {
        const auto entity = readEntity(r);
        if (!entity || containsId(snapshot.entities, entity->id)) {
            return std::nullopt; // entité invalide, ou en double
        }
        snapshot.entities.push_back(*entity);
    }
    return snapshot;
}

std::optional<GameMessage> readMessage(std::uint8_t type, ByteReader& r) {
    switch (static_cast<GameMessageType>(type)) {
    case GameMessageType::Inputs:
        return readInputs(r);
    case GameMessageType::Snapshot:
        return readSnapshot(r);
    }
    return std::nullopt; // type inconnu
}

} // namespace

GameMessageType typeOf(const GameMessage& message) {
    // L'ordre des types du variant suit les valeurs de GameMessageType (Inputs = 1, …).
    return static_cast<GameMessageType>(message.index() + 1);
}

std::vector<std::byte> encodeGameMessage(const GameMessage& message) {
    ByteWriter writer;
    std::visit([&writer](const auto& m) { writeBody(writer, m); }, message);
    return {writer.data().begin(), writer.data().end()};
}

std::optional<GameMessage> decodeGameMessage(std::uint8_t type, std::span<const std::byte> body) {
    ByteReader reader(body);
    auto message = readMessage(type, reader);
    if (!message || reader.remaining() != 0) {
        return std::nullopt; // contenu invalide, ou octets en trop
    }
    return message;
}

} // namespace odyssee::net

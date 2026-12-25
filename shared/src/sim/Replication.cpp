#include "odyssee/sim/Replication.hpp"

#include <algorithm>

namespace odyssee::sim {

net::EntityState toEntity(net::EntityId id, const PlayerState& state) {
    return net::EntityState{id, net::EntityKind::Player, state.position, state.yaw, state.flags};
}

net::OwnMotion toOwnMotion(const PlayerState& state) {
    return net::OwnMotion{state.velocity, state.stamina};
}

PlayerState restore(const net::EntityState& entity, const net::OwnMotion& own) {
    PlayerState state;
    state.position = entity.position;
    state.velocity = own.velocity;
    state.yaw = entity.yaw;
    state.pitch = 0;
    state.stamina = own.stamina;
    state.flags = entity.flags;
    return state;
}

net::ArenaState toArenaState(std::uint8_t species, bool closed, const Enclosure& enclosure) {
    return {species,
            closed,
            {enclosure.x, enclosure.y, enclosure.bottom},
            enclosure.yaw,
            static_cast<std::uint16_t>(enclosure.halfLength),
            static_cast<std::uint16_t>(enclosure.halfWidth),
            static_cast<std::uint16_t>(enclosure.top - enclosure.bottom)};
}

Enclosure enclosureOf(const net::ArenaState& arena) {
    Enclosure enclosure;
    enclosure.x = arena.center[0];
    enclosure.y = arena.center[1];
    enclosure.bottom = arena.center[2];
    enclosure.top = static_cast<std::int32_t>(
        std::min<std::int64_t>(std::int64_t{arena.center[2]} + arena.height, kMaxCoordinate));
    enclosure.yaw = arena.yaw;
    enclosure.halfLength = arena.halfLength;
    enclosure.halfWidth = arena.halfWidth;
    return enclosure;
}

} // namespace odyssee::sim

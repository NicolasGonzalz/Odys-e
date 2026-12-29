// L'apparence des joueurs, pour que les autres les voient tels qu'ils sont : survivant, objet tenu, pseudo.
#include "GameWorld.hpp"

namespace odyssee::server {

void GameWorld::announceLooks() {
    for (net::PlayerId id = 0; id < kMaxPlayers; ++id) {
        const PlayerControl* control = controlOf(id);
        if (!control) {
            continue;
        }
        const net::PlayerLook look = lookOf(*control);
        if (_looks[id] == look) {
            continue;
        }
        _looks[id] = look;
        for (net::PlayerId witness = 0; witness < kMaxPlayers; ++witness) {
            if (witness != id && _players[witness]) {
                _outbox[witness].push_back(look);
            }
        }
    }
}

void GameWorld::greetLooks(net::PlayerId player) {
    for (net::PlayerId id = 0; id < kMaxPlayers; ++id) {
        if (id != player && _looks[id]) {
            _outbox[player].push_back(*_looks[id]);
        }
    }
}

net::PlayerLook GameWorld::lookOf(const PlayerControl& control) const {
    const Inventory* inventory = inventoryOf(control.id);
    const std::size_t slot = control.lastCommand.heldSlot;
    const bool holds = inventory && slot < inventory->slots.size() && inventory->slots[slot].count > 0;
    const auto exposure = exposureOf(control.id);
    const bool masked = exposure && exposure->mask.worn;
    return net::PlayerLook{control.id, control.survivor ? control.survivor->value : net::kNoSurvivor,
                           holds ? inventory->slots[slot].item : net::kEmptyHands,
                           masked, control.name};
}

} // namespace odyssee::server

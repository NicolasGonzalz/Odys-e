// La carte du joueur (T074) d'après les événements MapChunks : la carte commune du monde et ses
// souvenirs pas encore reportés à une table de cartographie.
#pragma once

#include "odyssee/net/GameEvents.hpp"

#include <set>

namespace odyssee::godot {

class ExploredMap {
  public:
    void apply(const net::MapChunks& chunks);
    void clear();

    [[nodiscard]] const std::set<net::MapChunk>& shared() const { return _shared; }
    [[nodiscard]] const std::set<net::MapChunk>& pending() const { return _pending; }

  private:
    std::set<net::MapChunk> _shared;
    std::set<net::MapChunk> _pending;
};

} // namespace odyssee::godot

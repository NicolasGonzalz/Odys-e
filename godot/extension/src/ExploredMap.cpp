#include "ExploredMap.hpp"

namespace odyssee::godot {

void ExploredMap::apply(const net::MapChunks& chunks) {
    std::set<net::MapChunk>& layer = chunks.layer == net::MapLayer::Shared ? _shared : _pending;
    if (chunks.reset) {
        layer.clear();
    }
    layer.insert(chunks.chunks.begin(), chunks.chunks.end());
}

void ExploredMap::clear() {
    _shared.clear();
    _pending.clear();
}

} // namespace odyssee::godot

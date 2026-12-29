#include "resources/Harvesting.hpp"

namespace odyssee::server {

namespace {

/// Ce que donne la ressource entière et sa cadence, avec un outil donné ou à la main.
struct Pace {
    std::uint32_t total = 0;
    std::uint32_t hitTicks = 1;
};

std::optional<Pace> paceWith(const data::ResourceDef& type, HeldTool tool) {
    for (const data::ResourceTool& listed : type.tools) {
        if (tool == listed.item) {
            return Pace{listed.total, listed.hitTicks};
        }
    }
    if (!type.handAllowed) {
        return std::nullopt;
    }
    return Pace{std::uint32_t{type.yield.count} * type.hits, type.hitTicks};
}

/// Part du total que rapporte le prochain coup. Le reste de la division tombe sur les derniers
/// coups, les mêmes pour tous les outils : un meilleur outil ne donne donc jamais moins, et une
/// ressource finie avec un autre outil reste entre les totaux des deux.
std::uint16_t shareOfHit(std::uint32_t total, std::uint16_t hits, std::uint16_t hitsLeft) {
    const std::uint32_t extra = hitsLeft <= total % hits ? 1 : 0;
    return static_cast<std::uint16_t>(total / hits + extra);
}

} // namespace

ResourceNode freshNode(const data::ResourceDef& type) {
    return ResourceNode{type.id, type.hits, 0};
}

std::optional<std::uint32_t> hitInterval(const data::ResourceDef& type, HeldTool tool) {
    const auto pace = paceWith(type, tool);
    return pace ? std::optional(pace->hitTicks) : std::nullopt;
}

std::optional<Harvest> tryHarvest(ResourceNode& node, const data::ResourceDef& type,
                                  HeldTool tool) {
    const auto pace = paceWith(type, tool);
    if (node.depleted() || !pace) {
        return std::nullopt;
    }

    const std::uint16_t count = shareOfHit(pace->total, type.hits, node.hitsLeft);
    --node.hitsLeft;
    if (node.depleted()) {
        node.regrowTicksLeft = type.regrowTicks;
    }
    return Harvest{type.yield.item, count};
}

void stepRegrowth(ResourceNode& node, const data::ResourceDef& type) {
    if (!node.depleted()) {
        return;
    }
    if (node.regrowTicksLeft > 0) {
        --node.regrowTicksLeft;
    }
    if (node.regrowTicksLeft == 0) {
        node.hitsLeft = type.hits;
    }
}

} // namespace odyssee::server

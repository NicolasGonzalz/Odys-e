// Équilibrage de la récolte et du butin, mesuré dans le monde avec les vraies données (data/) :
// durée et quantité par outil, ressource finie avec un autre outil, bonus rares.
#include "GameWorld.hpp"
#include "resources/BonusLoot.hpp"
#include "resources/Harvesting.hpp"

#include "odyssee/data/Catalog.hpp"
#include "odyssee/data/ResourceCatalog.hpp"
#include "odyssee/net/Quantize.hpp"

#include <doctest/doctest.h>

#include <algorithm>
#include <cstddef>
#include <cstdint>
#include <initializer_list>
#include <limits>
#include <optional>
#include <string>
#include <string_view>
#include <vector>

using namespace odyssee;
using namespace odyssee::server;

namespace {

const std::string kDataDir = std::string(ODYSSEE_SOURCE_DIR) + "/data";

const data::Catalog& items() {
    static const data::Catalog catalog = *data::Catalog::fromDirectory(kDataDir).catalog;
    return catalog;
}

const data::ResourceCatalog& types() {
    static const data::ResourceCatalog catalog =
        *data::ResourceCatalog::fromDirectory(kDataDir, items()).catalog;
    return catalog;
}

data::ItemId itemNamed(std::string_view key) {
    const auto item = items().findItem(key);
    REQUIRE(item.has_value());
    return *item;
}

/// Le joueur 0, `tool` en main (vide : à mains nues), devant deux ressources du même type, l'une
/// derrière l'autre : la seconde est frappée dès que la première est vidée.
GameWorld worldFacing(std::string_view resource, std::string_view tool) {
    GameWorld world;
    world.useCatalog(items());
    world.syncPlayers(std::vector<ConnectedPlayer>{{0, 1}});
    if (!tool.empty()) {
        CHECK(world.giveItem(0, itemNamed(tool), 1) == 0);
    }
    auto near = world.motionOf(0).value().position;
    near[1] -= 384;
    auto far = near;
    far[1] -= 128;
    const data::ResourceTypeId type = types().find(resource)->id;
    CHECK(world.addResources(types(), std::vector<PlacedResource>{{type, near, 0}, {type, far, 0}}) ==
          2);
    return world;
}

void holdPrimary(GameWorld& world, net::Tick tick) {
    net::InputCommand command;
    command.yaw = net::quantizeYaw(270.0f);
    command.buttons = static_cast<std::uint16_t>(net::InputButton::Primary);
    world.receiveInputs(0, net::InputBatch{tick, {command}});
    world.step();
}

struct Measure {
    std::uint32_t ticks = 0; ///< du premier coup jusqu'à pouvoir frapper la ressource suivante
    std::uint32_t count = 0;

    friend bool operator==(const Measure&, const Measure&) = default;
};

/// Récolte une ressource entière, clic gauche maintenu.
Measure harvestWhole(std::string_view resource, std::string_view tool) {
    GameWorld world = worldFacing(resource, tool);
    const data::ItemId item = types().find(resource)->yield.item;
    const net::EntityId second = net::kFirstResourceEntity + 1;
    const std::uint16_t full = world.resourceNode(second)->hitsLeft;

    Measure measure;
    for (net::Tick tick = 1; tick < 1000; ++tick) {
        const std::uint32_t before = countItem(*world.inventoryOf(0), item);
        holdPrimary(world, tick);
        if (world.resourceNode(second)->hitsLeft < full) {
            measure.ticks = tick - 1;
            measure.count = before;
            break;
        }
    }
    MESSAGE(resource, ", ", tool.empty() ? "main" : tool, " : ", measure.count, " en ",
            measure.ticks / 20.0, " s");
    return measure;
}

/// Les outils cités par un type, et la main si elle suffit.
std::vector<HeldTool> usableTools(const data::ResourceDef& type) {
    std::vector<HeldTool> tools;
    if (type.handAllowed) {
        tools.push_back(kBareHands);
    }
    for (const data::ResourceTool& tool : type.tools) {
        tools.emplace_back(tool.item);
    }
    return tools;
}

/// Total d'une ressource pleine dont le coup n° k est donné avec `sequence[k]`.
std::uint32_t totalWith(const data::ResourceDef& type, const std::vector<HeldTool>& sequence) {
    ResourceNode node = freshNode(type);
    std::uint32_t total = 0;
    for (const HeldTool& tool : sequence) {
        const auto harvest = tryHarvest(node, type, tool);
        REQUIRE(harvest.has_value());
        CHECK(harvest->count >= 1);
        total += harvest->count;
    }
    CHECK(node.depleted());
    return total;
}

/// La suite d'outils n° `index` : l'indice écrit en base « nombre d'outils ».
std::vector<HeldTool> sequenceAt(std::size_t index, const std::vector<HeldTool>& tools,
                                 std::size_t length) {
    std::vector<HeldTool> sequence;
    for (std::size_t i = 0; i < length; ++i) {
        sequence.push_back(tools[index % tools.size()]);
        index /= tools.size();
    }
    return sequence;
}

/// Combien de ressources du type sur `trials` donnent ce bonus.
int bonusesIn(std::string_view resource, std::string_view item, int trials) {
    SeededRandom random(0x0D1);
    const data::ItemId wanted = itemNamed(item);
    int found = 0;
    for (int i = 0; i < trials; ++i) {
        const auto bonuses = rollBonuses(*types().find(resource), random);
        found += static_cast<int>(std::ranges::count(bonuses, wanted, &Harvest::item));
    }
    return found;
}

} // namespace

TEST_CASE("Équilibrage : durée et quantité d'une ressource entière, selon l'outil") {
    CHECK(harvestWhole("tree", "") == Measure{240, 4});
    CHECK(harvestWhole("tree", "stone_axe") == Measure{120, 8});
    CHECK(harvestWhole("tree", "metal_axe") == Measure{60, 10});

    CHECK(harvestWhole("rock", "") == Measure{240, 5});
    CHECK(harvestWhole("rock", "stone_pickaxe") == Measure{120, 10});
    CHECK(harvestWhole("rock", "metal_pickaxe") == Measure{60, 15});

    CHECK(harvestWhole("ore_vein", "") == Measure{0, 0}); // jamais à la main
    CHECK(harvestWhole("ore_vein", "stone_pickaxe") == Measure{160, 6});
    CHECK(harvestWhole("ore_vein", "metal_pickaxe") == Measure{80, 10});
}

TEST_CASE("Équilibrage : le mauvais outil ne fait pas mieux que la main") {
    CHECK(harvestWhole("tree", "metal_pickaxe") == Measure{240, 4});
    CHECK(harvestWhole("rock", "metal_axe") == Measure{240, 5});
    CHECK(harvestWhole("ore_vein", "metal_axe") == Measure{0, 0});
}

TEST_CASE("Équilibrage : entamée avec un outil, finie avec un autre, entre les deux totaux") {
    for (const data::ResourceDef& type : types().types()) {
        CAPTURE(type.key);
        const std::vector<HeldTool> tools = usableTools(type);
        std::uint32_t least = std::numeric_limits<std::uint32_t>::max();
        std::uint32_t most = 0;
        std::size_t sequences = 1;
        for (const HeldTool& tool : tools) {
            const auto total = totalWith(type, std::vector<HeldTool>(type.hits, tool));
            least = std::min(least, total);
            most = std::max(most, total);
        }
        for (std::size_t hit = 0; hit < type.hits; ++hit) {
            sequences *= tools.size();
        }
        for (std::size_t i = 0; i < sequences; ++i) {
            const std::uint32_t mixed = totalWith(type, sequenceAt(i, tools, type.hits));
            CHECK(mixed >= least);
            CHECK(mixed <= most);
        }
    }
}

TEST_CASE("Bonus : la fréquence suit la chance des données, le même tirage se répète") {
    const auto near = [](int found, int expected) {
        return found > expected * 9 / 10 && found < expected * 11 / 10;
    };
    CHECK(near(bonusesIn("hardware_shelf", "crowbar", 100'000), 20'000));
    CHECK(near(bonusesIn("gun_locker", "pistol", 100'000), 15'000));
    CHECK(near(bonusesIn("gun_locker", "shotgun", 100'000), 10'000));
    CHECK(near(bonusesIn("ammo_locker", "pistol", 100'000), 4'000));
    CHECK(bonusesIn("tree", "pistol", 1'000) == 0);
    CHECK(bonusesIn("gun_locker", "pistol", 500) == bonusesIn("gun_locker", "pistol", 500));
}

TEST_CASE("Bonus : un seul tirage par rayon vidé, à mains nues, et l'objet arrive dans le sac") {
    const auto crowbarsAfter = [](std::uint64_t seed) {
        GameWorld world = worldFacing("hardware_shelf", "");
        world.seedLoot(seed);
        for (net::Tick tick = 1; tick <= 31; ++tick) { // coups aux ticks 1, 16 et 31
            CHECK(countItem(*world.inventoryOf(0), itemNamed("crowbar")) == 0);
            holdPrimary(world, tick);
        }
        CHECK(world.resourceNode(net::kFirstResourceEntity)->depleted());
        CHECK(countItem(*world.inventoryOf(0), itemNamed("ingot")) == 6); // le gain ne change pas
        return countItem(*world.inventoryOf(0), itemNamed("crowbar"));
    };

    int found = 0;
    for (std::uint64_t seed = 0; seed < 100; ++seed) {
        const auto count = crowbarsAfter(seed);
        CHECK(count <= 1);
        CHECK(count == crowbarsAfter(seed)); // même graine, même butin
        found += count == 1 ? 1 : 0;
    }
    CHECK(found >= 8); // 20 attendus
    CHECK(found <= 35);
}

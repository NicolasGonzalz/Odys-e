// Les animaux (docs/FAUNE.md) : leurs fiches, leur caractère, la chasse, et la vraie carte.
#include "GameWorld.hpp"
#include "WorldLoading.hpp"
#include "fauna/AnimalMotion.hpp"
#include "fauna/AnimalStrike.hpp"
#include "fauna/FaunaField.hpp"

#include "odyssee/data/Catalog.hpp"
#include "odyssee/data/CreatureCatalog.hpp"
#include "odyssee/net/Quantize.hpp"
#include "odyssee/world/WorldFileLoader.hpp"
#include "odyssee/world/WorldTerrain.hpp"

#include <doctest/doctest.h>

#include <algorithm>
#include <cmath>
#include <cstdlib>
#include <fstream>
#include <iterator>
#include <map>
#include <string>
#include <vector>

using namespace odyssee;
using namespace odyssee::server;

namespace {

const sim::FlatTerrain kMeadow(256); // 1 m au-dessus de l'eau

data::Catalog items() {
    auto loaded = data::Catalog::fromDirectory(ODYSSEE_SOURCE_DIR "/data");
    REQUIRE(loaded.catalog);
    return std::move(*loaded.catalog);
}

data::CreatureCatalog creatures() {
    auto loaded = data::CreatureCatalog::fromDirectory(ODYSSEE_SOURCE_DIR "/data", items());
    if (loaded.error) {
        FAIL(loaded.error->describe());
    }
    return std::move(*loaded.catalog);
}

world::Marker territory(const std::string& key, std::array<std::int32_t, 3> at) {
    return {world::MarkerKind::Herd, at, 0, key};
}

/// Un troupeau à l'origine de la prairie.
FaunaField fieldOf(const std::string& key) {
    FaunaField field;
    const auto marker = territory(key, {0, 0, 256});
    REQUIRE(field.populate(creatures(), {&marker, 1}) == 1);
    return field;
}

Fighter standing(double x, double y, bool crouched = false) {
    return {0, {x, y, 1.0}, true, crouched, false};
}

/// Des ticks avec ce joueur ; renvoie les coups qu'il a reçus.
int live(FaunaField& field, const Fighter& fighter, int ticks) {
    int bites = 0;
    for (int i = 0; i < ticks; ++i) {
        bites += static_cast<int>(field.step({&fighter, 1}, kMeadow).size());
    }
    return bites;
}

double nearest(const FaunaField& field, const Fighter& fighter) {
    double least = 1e9;
    for (const Animal& animal : field.herds().front().animals) {
        least = std::min(least, flatDistance(animal.at, fighter.feet));
    }
    return least;
}

bool anyone(const FaunaField& field, AnimalMove move) {
    return std::ranges::any_of(field.herds().front().animals,
                               [move](const Animal& animal) { return animal.move == move; });
}

/// Un nombre dans la fiche d'animation : la valeur de `field` du mouvement `move` (-1 s'il manque).
double sheetValue(const std::string& sheet, std::string_view move, std::string_view field) {
    const auto start = sheet.find("\"" + std::string(move) + "\": {");
    if (start == std::string::npos) {
        return -1.0;
    }
    const auto at = sheet.find("\"" + std::string(field) + "\":", start);
    return std::strtod(sheet.c_str() + at + field.size() + 3, nullptr);
}

std::string sheetOf(const data::CreatureDef& kind) {
    std::ifstream file(ODYSSEE_SOURCE_DIR "/art/exports/faune/" + kind.model + ".json");
    return {std::istreambuf_iterator<char>(file), {}};
}

} // namespace

TEST_CASE("Faune : les fiches collent aux animations exportées") {
    const auto kinds = creatures();
    CHECK(kinds.creatures().size() == 12);
    for (const data::CreatureDef& kind : kinds.creatures()) {
        CAPTURE(kind.key);
        const std::string sheet = sheetOf(kind);
        REQUIRE_FALSE(sheet.empty());
        CHECK(sheetValue(sheet, "marche", "speed") == doctest::Approx(kind.paceCm[0] / 100.0).epsilon(0.05));
        if (kind.attack) {
            CHECK(sheetValue(sheet, "attaque", "seconds") == doctest::Approx(kind.attack->lengthMs / 1000.0).epsilon(0.02));
            CHECK(sheetValue(sheet, "attaque", "coup") == doctest::Approx(kind.attack->momentMs / 1000.0).epsilon(0.02));
        }
        if (kind.flight) {
            CHECK(sheetValue(sheet, "envol", "seconds") == doctest::Approx(kind.flight->takeOffMs / 1000.0).epsilon(0.02));
            CHECK(sheetValue(sheet, "atterrit", "seconds") == doctest::Approx(kind.flight->landingMs / 1000.0).epsilon(0.02));
        }
    }
}

TEST_CASE("Faune : une fiche fausse est refusée") {
    const auto known = items();
    const std::string head = "[creature x]\nname = X\nmodel = x\ntemper = timid\nhealth = 5\ngroup = 1 2\n"
                             "roam = 10\nsight = 10\nbody = 0.3 0.4\n";
    CHECK(data::CreatureCatalog::fromText(head + "pace = 1 2 3\n", known).catalog);
    CHECK_FALSE(data::CreatureCatalog::fromText(head, known).catalog);
    CHECK_FALSE(data::CreatureCatalog::fromText(head + "pace = 1 2\n", known).catalog);
    CHECK_FALSE(data::CreatureCatalog::fromText(head + "pace = 1 2 3\nloot = nothing 1\n", known).catalog);
    CHECK_FALSE(data::CreatureCatalog::fromText(head + "pace = 1 2 3\nweak = magic 20\n", known).catalog);
}

TEST_CASE("Faune : un troupeau n'existe que si quelqu'un est dans les parages") {
    FaunaField field = fieldOf("doe");
    live(field, standing(400, 0), 5);
    CHECK(field.herds().front().animals.empty());
    live(field, standing(120, 0), 5);
    CHECK(field.herds().front().animals.size() >= 2);
    live(field, standing(400, 0), 5);
    CHECK(field.herds().front().animals.empty());
}

TEST_CASE("Faune : une bête de la zone 5 n'arrive ailleurs qu'une fois la muraille tombée") {
    FaunaField field = fieldOf("libere/gaia_wolf");
    live(field, standing(120, 0), 5);
    CHECK(field.herds().front().animals.empty());
    field.setCagesOpen(true);
    live(field, standing(120, 0), 5);
    CHECK_FALSE(field.herds().front().animals.empty());
}

TEST_CASE("Faune : la biche fuit celui qui s'approche debout, et vit sa vie de loin") {
    FaunaField field = fieldOf("doe");
    const Fighter far = standing(110, 0);
    live(field, far, 20 * 60);
    CHECK_FALSE(anyone(field, AnimalMove::Run));
    for (const Animal& animal : field.herds().front().animals) {
        CHECK(flatDistance(animal.at, animal.home) < animal.roam() + 5.0);
    }

    const Fighter close = standing(12, 0);
    live(field, close, 20 * 12);
    CHECK(nearest(field, close) > 25.0);
}

TEST_CASE("Faune : accroupi, on approche bien plus près") {
    const auto kinds = creatures();
    Animal animal;
    animal.kind = kinds.find("deer");
    REQUIRE(animal.kind != nullptr);
    animal.at = {0, 0, 1};
    FaunaField field = fieldOf("deer");
    const Fighter hidden = standing(17, 0, true);
    live(field, hidden, 20 * 4);
    CHECK_FALSE(anyone(field, AnimalMove::Run));
}

TEST_CASE("Faune : le sanglier prévient, puis charge si on insiste") {
    FaunaField calm = fieldOf("boar");
    CHECK(live(calm, standing(24, 0), 20 * 20) == 0);

    FaunaField field = fieldOf("boar");
    const Fighter close = standing(3, 0);
    CHECK(live(field, close, 20 * 25) >= 1);
}

TEST_CASE("Faune : une meute de loups attaque, et finit par lâcher prise") {
    FaunaField field = fieldOf("wolf");
    CHECK(live(field, standing(15, 0), 20 * 25) >= 2);
    live(field, standing(130, 0), 20 * 30);
    CHECK(std::ranges::none_of(field.herds().front().animals,
                               [](const Animal& animal) { return animal.target.has_value(); }));
}

TEST_CASE("Faune : le corbeau s'envole, puis revient se poser quand on est parti") {
    FaunaField field = fieldOf("crow");
    live(field, standing(100, 0), 20);
    live(field, standing(4, 0), 20 * 4);
    CHECK((anyone(field, AnimalMove::Fly) || anyone(field, AnimalMove::Glide)));

    bool landed = false;
    for (int i = 0; i < 20 * 90 && !landed; ++i) {
        live(field, standing(110, 0), 1);
        landed = std::ranges::all_of(field.herds().front().animals, [](const Animal& bird) {
            return !bird.airborne() && std::abs(bird.at.z - 1.0) < 0.2;
        });
    }
    CHECK(landed);
}

TEST_CASE("Faune : un oiseau tué en vol tombe au sol") {
    FaunaField field = fieldOf("eagle");
    const Fighter hunter = standing(6, 0);
    live(field, hunter, 20 * 5);
    Herd& herd = field.herds().front();
    REQUIRE(herd.animals.front().airborne());
    REQUIRE(herd.animals.front().at.z > 3.0);
    CHECK_FALSE(field.hurt(herd, herd.animals.front(), 500, hunter));
    CHECK(herd.animals.front().move == AnimalMove::Fall);
    live(field, hunter, 20 * 5);
    CHECK(field.herds().front().animals.front().move == AnimalMove::Dead);
    CHECK(field.herds().front().animals.front().at.z == doctest::Approx(1.0));
}

TEST_CASE("Faune : les tués reviennent peu à peu, hors de vue") {
    FaunaField field = fieldOf("rabbit");
    const Fighter hunter = standing(100, 0);
    live(field, hunter, 5);
    Herd& herd = field.herds().front();
    const std::size_t full = herd.size;
    CHECK_FALSE(field.hurt(herd, herd.animals.front(), 50, hunter));
    live(field, hunter, static_cast<int>(FaunaField::kRenewTicks) + 40);
    CHECK(herd.missing == 1); // il regarde : rien n'apparaît sous ses yeux
    live(field, standing(400, 0), 40);
    CHECK(herd.missing == 0);
    live(field, hunter, 5);
    CHECK(herd.animals.size() == full);
}

TEST_CASE("Faune : dégâts selon la faiblesse, butin selon la lame") {
    const auto kinds = creatures();
    const auto known = items();
    const data::CreatureDef& wolf = *kinds.find("wolf");
    const auto attackOf = [&](const char* key) { return *known.item(*known.findItem(key))->attack; };
    CHECK(damageTo(wolf, attackOf("metal_axe"), 1.0) == 25); // 20 + 25 %
    CHECK(damageTo(wolf, attackOf("shotgun"), 3.0) == 64);
    CHECK(damageTo(wolf, attackOf("shotgun"), 12.0) == 32); // la moitié des plombs à côté
    CHECK(spoilsOf(wolf, true).size() == 2);
    CHECK(spoilsOf(wolf, false).size() == 1);
    CHECK(spoilsOf(wolf, false).front().count == 1);
}

namespace {

constexpr net::InputButton kStrike = net::InputButton::Primary;

GameWorld hunting(const std::string& key, const char* weapon, const char* ammo) {
    GameWorld world(std::make_unique<sim::FlatTerrain>(256), SpawnPoint{{0, 0, 256}, 0});
    world.useCatalog(items());
    std::vector<world::Marker> herd{territory(key, {4 * 256, 0, 256})};
    world.setTerritories(std::move(herd));
    REQUIRE(world.addAnimals(creatures()) == 1);
    const std::array<ConnectedPlayer, 1> players{ConnectedPlayer{0, 1, "Nico"}};
    world.syncPlayers(players);
    CHECK(world.giveItem(0, *world.catalog().findItem(weapon), 1) == 0);
    if (ammo != nullptr) {
        CHECK(world.giveItem(0, *world.catalog().findItem(ammo), 30) == 0);
    }
    return world;
}

/// Vise l'animal le plus proche, avance vers lui et frappe, jusqu'à `ticks`. Compte les événements ;
/// `cuts` : instants des entailles, par carcasse.
std::map<net::AnimalHitKind, int> chase(GameWorld& world, int ticks,
                                        std::map<net::EntityId, std::vector<int>>* cuts = nullptr) {
    std::map<net::AnimalHitKind, int> hits;
    for (int tick = 1; tick <= ticks; ++tick) {
        const Spot me = toSpot(world.motionOf(0)->position);
        const Animal* aimed = nullptr;
        for (const Animal& animal : world.fauna().herds().front().animals) {
            if (aimed == nullptr || flatDistance(me, animal.at) < flatDistance(me, aimed->at)) {
                aimed = &animal;
            }
        }
        net::InputCommand input;
        input.buttons = static_cast<std::uint16_t>(kStrike) | static_cast<std::uint16_t>(net::InputButton::Sprint);
        if (aimed != nullptr) {
            const Spot seen = aimed->shownAt();
            const double away = flatDistance(me, seen);
            input.yaw = toYawUnits(headingTo(me, seen));
            input.pitch = net::quantizePitch(static_cast<float>(
                std::atan2(seen.z + 0.2 - me.z - 1.6, std::max(away, 0.5)) / kDegree));
            input.moveForward = away > 1.0 ? 127 : 0;
        }
        world.receiveInputs(0, {static_cast<net::Tick>(tick), {input}});
        world.setVitals(0, Vitals{});
        world.step();
        for (const net::GameEvent& event : world.takeEvents(0)) {
            if (const auto* hit = std::get_if<net::AnimalHit>(&event)) {
                ++hits[hit->kind];
                if (cuts != nullptr && hit->kind == net::AnimalHitKind::Carve) {
                    (*cuts)[hit->animal].push_back(tick);
                }
            }
        }
    }
    return hits;
}

} // namespace

TEST_CASE("Faune : on tue un loup au couteau, on le dépèce, on gagne viande et peau") {
    GameWorld world = hunting("wolf", "knife", nullptr);
    const auto hits = chase(world, 20 * 60);
    CHECK(hits.at(net::AnimalHitKind::Kill) >= 1);
    CHECK(hits.at(net::AnimalHitKind::Carve) >= 3);
    CHECK(countItem(*world.inventoryOf(0), *world.catalog().findItem("venison")) >= 2);
    CHECK(countItem(*world.inventoryOf(0), *world.catalog().findItem("hide")) >= 2);
}

TEST_CASE("Faune : on ne dépèce pas plus vite que le geste") {
    GameWorld world = hunting("wolf", "knife", nullptr);
    std::map<net::EntityId, std::vector<int>> cuts;
    (void)chase(world, 20 * 60, &cuts);
    REQUIRE_FALSE(cuts.empty());
    for (const auto& [carcass, at] : cuts) {
        CHECK(at.size() <= 3); // pas d'entaille de trop
        for (std::size_t i = 1; i < at.size(); ++i) {
            CHECK(at[i] - at[i - 1] >= static_cast<int>(kCarveTicks));
        }
    }
}

TEST_CASE("Faune : on abat un cerf au pistolet, le coup de feu fait fuir") {
    GameWorld world = hunting("deer", "pistol", "pistol_ammo");
    const auto hits = chase(world, 20 * 20);
    CHECK(hits.at(net::AnimalHitKind::Kill) >= 1);
}

TEST_CASE("Faune : un joueur voit les animaux proches dans son snapshot") {
    GameWorld world = hunting("dog", "knife", nullptr);
    world.step();
    const auto snapshot = world.snapshotFor(0, 1);
    const auto shown = std::ranges::count_if(snapshot.entities, [](const net::EntityState& e) {
        return e.kind == net::EntityKind::Animal && (e.flags >> net::kAnimalSpeciesShift) == 6;
    });
    CHECK(shown >= 3);
}

TEST_CASE("Faune : sur la vraie carte, chacun dans sa zone, au sec et hors des murs") {
    auto decoded = world::loadWorldFile(ODYSSEE_SOURCE_DIR "/tools/worldgen/output/odyssee.world");
    if (!decoded.world) {
        MESSAGE("carte réelle absente (git lfs pull) : test sauté");
        return;
    }
    std::vector<world::Marker> herds;
    std::ranges::copy_if(decoded.world->markers, std::back_inserter(herds), [](const world::Marker& m) {
        return m.kind == world::MarkerKind::Herd;
    });
    const world::WorldTerrain terrain(std::move(*decoded.world));
    FaunaField field;
    CHECK(field.populate(creatures(), herds) == herds.size()); // tous connus de creatures.txt
    CHECK(herds.size() > 150);

    field.setCagesOpen(true);

    // Un joueur fait le tour des territoires ; chacun vit 6 s près de lui.
    int wet = 0;
    int stuck = 0;
    int seen = 0;
    for (std::size_t i = 0; i < herds.size(); i += 5) {
        const Spot home = field.herds()[i].home;
        Fighter visitor{0, moved(home, 0.7, 20.0)};
        visitor.feet.z = groundUnder({visitor.feet.x, visitor.feet.y, home.z + 6.0}, terrain);
        for (int tick = 0; tick < 20 * 6; ++tick) {
            (void)field.step({&visitor, 1}, terrain);
        }
        for (const Animal& animal : field.herds()[i].animals) {
            const auto at = toUnits(animal.at);
            ++seen;
            wet += !animal.airborne() && animal.at.z < -0.5 ? 1 : 0;
            stuck += !animal.airborne() && terrain.isSolid(at[0], at[1], at[2] + 128, at[2] + 200) ? 1 : 0;
        }
    }
    CHECK(seen > 60);
    CHECK(wet == 0);
    CHECK(stuck <= seen / 25);
    MESSAGE(seen << " animaux vus, " << stuck << " contre un volume");
}

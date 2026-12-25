#include "odyssee/net/ByteBuffer.hpp"
#include "odyssee/net/GameEvents.hpp"

#include <doctest/doctest.h>

#include <cstddef>
#include <vector>

using namespace odyssee::net;

TEST_CASE("GameEvents : aller-retour de l'inventaire et d'une demande de déplacement") {
    InventoryContents contents;
    contents.slots[0] = {3, 12};
    contents.slots[24] = {41, 1};
    for (const GameEvent& event : {GameEvent{contents}, GameEvent{MoveItem{2, 17}}}) {
        const auto decoded = decodeGameEvent(encodeGameEvent(event));
        REQUIRE(decoded);
        CHECK(*decoded == event);
    }
}

TEST_CASE("GameEvents : messages invalides refusés") {
    auto bytes = encodeGameEvent(MoveItem{0, 1});
    bytes[2] = std::byte{kInventorySlots}; // case hors limites
    CHECK_FALSE(decodeGameEvent(bytes));

    bytes = encodeGameEvent(MoveItem{0, 1});
    bytes.push_back(std::byte{0}); // octet en trop
    CHECK_FALSE(decodeGameEvent(bytes));

    InventoryContents contents;
    contents.slots[0] = {5, 0}; // un objet dans une case vide
    CHECK_FALSE(decodeGameEvent(encodeGameEvent(contents)));

    CHECK_FALSE(decodeGameEvent(std::vector<std::byte>{std::byte{99}})); // type inconnu
    CHECK_FALSE(decodeGameEvent(std::vector<std::byte>{}));
    bytes = encodeGameEvent(InventoryContents{});
    bytes.pop_back(); // tronqué
    CHECK_FALSE(decodeGameEvent(bytes));
}

TEST_CASE("GameEvents : artisanat, demande et réponse") {
    for (const GameEvent& event :
         {GameEvent{CraftRequest{7}}, GameEvent{CraftStatus{7, CraftOutcome::Started, 120}},
          GameEvent{CraftStatus{2, CraftOutcome::MissingIngredients, 0}}}) {
        const auto decoded = decodeGameEvent(encodeGameEvent(event));
        REQUIRE(decoded);
        CHECK(*decoded == event);
    }
    auto bytes = encodeGameEvent(CraftStatus{1, CraftOutcome::Done, 0});
    bytes[3] = std::byte{9}; // issue inconnue
    CHECK_FALSE(decodeGameEvent(bytes));
}

TEST_CASE("GameEvents : mort du joueur (T052), avec ou sans sac") {
    for (const GameEvent& event : {GameEvent{PlayerDied{8192}}, GameEvent{PlayerDied{0}}}) {
        const auto decoded = decodeGameEvent(encodeGameEvent(event));
        REQUIRE(decoded);
        CHECK(*decoded == event);
    }
    auto bytes = encodeGameEvent(PlayerDied{8192});
    bytes.pop_back(); // tronqué
    CHECK_FALSE(decodeGameEvent(bytes));
}

TEST_CASE("GameEvents : survivants et journal (T049)") {
    const std::vector<GameEvent> events{ChooseSurvivor{2}, SurvivorStatus{1, 0b0110, true},
                                        SurvivorStatus{kNoSurvivor, 0, false},
                                        JournalEntry{26, ClueVersion::Generic, 3},
                                        ClueLocked{4, 0}};
    for (const GameEvent& event : events) {
        const auto decoded = decodeGameEvent(encodeGameEvent(event));
        REQUIRE(decoded);
        CHECK(*decoded == event);
    }
    auto bytes = encodeGameEvent(JournalEntry{1, ClueVersion::Full, 0});
    bytes[3] = std::byte{7}; // version inconnue
    CHECK_FALSE(decodeGameEvent(bytes));
    CHECK_FALSE(decodeGameEvent(encodeGameEvent(ChooseSurvivor{kNoSurvivor})));
}

TEST_CASE("GameEvents : ressource frappée") {
    const GameEvent event{ResourceStruck{4100, 3}};
    const auto decoded = decodeGameEvent(encodeGameEvent(event));
    REQUIRE(decoded);
    CHECK(*decoded == event);
    CHECK_FALSE(decodeGameEvent(encodeGameEvent(ResourceStruck{4100, odyssee::kMaxPlayers}))); // joueur inconnu
    auto bytes = encodeGameEvent(event);
    bytes.pop_back(); // tronqué
    CHECK_FALSE(decodeGameEvent(bytes));
}

TEST_CASE("GameEvents : apparence d'un joueur") {
    const GameEvent event{PlayerLook{2, 1, 11, true, "Mara"}};
    const auto decoded = decodeGameEvent(encodeGameEvent(event));
    REQUIRE(decoded);
    CHECK(*decoded == event);
    CHECK_FALSE(decodeGameEvent(encodeGameEvent(PlayerLook{odyssee::kMaxPlayers, 1, 0, false, "x"})));
    CHECK_FALSE(decodeGameEvent(encodeGameEvent(PlayerLook{0, 1, 0, false, std::string(200, 'x')}))); // pseudo trop long
}

TEST_CASE("GameEvents : carte (T074)") {
    const MapChunks chunks{MapLayer::Pending, true, {{-3, 7}, {120, -40}}};
    const auto decoded = decodeGameEvent(encodeGameEvent(chunks));
    REQUIRE(decoded);
    CHECK(std::get<MapChunks>(*decoded) == chunks);

    auto bytes = encodeGameEvent(MapChunks{MapLayer::Shared, false, {{1, 2}}});
    bytes[1] = std::byte{3}; // couche inconnue
    CHECK_FALSE(decodeGameEvent(bytes));
    bytes = encodeGameEvent(MapChunks{MapLayer::Shared, false, {{1, 2}}});
    bytes[3] = std::byte{2}; // deux carrés annoncés, un seul présent
    CHECK_FALSE(decodeGameEvent(bytes));
}

TEST_CASE("GameEvents : trame principale") {
    const std::vector<GameEvent> events{QuestState{0x03, 1, 2}, QuestState{0, odyssee::net::kNoMilestone, 0},
                                        RelicState{1, true, {-5, 600, 7}}, RelicState{0, false, {}}, UseMechanism{4},
                                        RideStarted{10}, EnterCode{12, 4172}, CodeRefused{16}};
    for (const GameEvent& event : events) {
        const auto decoded = decodeGameEvent(encodeGameEvent(event));
        REQUIRE(decoded);
        CHECK(*decoded == event);
        auto bytes = encodeGameEvent(event);
        bytes.pop_back(); // tronqué
        CHECK_FALSE(decodeGameEvent(bytes));
    }
    CHECK_FALSE(decodeGameEvent(encodeGameEvent(QuestState{0, 99, 0})));   // étape inconnue
    CHECK_FALSE(decodeGameEvent(encodeGameEvent(UseMechanism{200})));      // mécanisme inconnu
    CHECK_FALSE(decodeGameEvent(encodeGameEvent(RideStarted{4})));         // pas un wagon
    CHECK_FALSE(decodeGameEvent(encodeGameEvent(EnterCode{4, 1000})));     // pas un pavé
    CHECK_FALSE(decodeGameEvent(encodeGameEvent(EnterCode{12, 10000})));   // cinq chiffres
    CHECK_FALSE(decodeGameEvent(encodeGameEvent(RelicState{200, true, {}})));
}

TEST_CASE("GameEvents : combat contre un boss") {
    const std::vector<GameEvent> events{BossStatus{10752, 420, 600}, BossStatus{10752, 0, 0},
                                        BossHit{10752, 3, BossHitKind::Weak, 30},
                                        PlayerHurt{50, 16384}, WeaponFired{1, 24},
                                        WeaponReload{1, 24, 48}, WeaponReload{0, 24, 0},
                                        AnimalHit{11264, 2, AnimalHitKind::Kill, 40},
                                        ArenaState{4, true, {1000, -2000, 300}, 512, 4096, 3000, 2560},
                                        ArenaState{1, false, {5, 6, 7}, 0, 11000, 0, 9000}};
    for (const GameEvent& event : events) {
        const auto decoded = decodeGameEvent(encodeGameEvent(event));
        REQUIRE(decoded);
        CHECK(*decoded == event);
        auto bytes = encodeGameEvent(event);
        bytes.pop_back(); // tronqué
        CHECK_FALSE(decodeGameEvent(bytes));
    }
    CHECK_FALSE(decodeGameEvent(encodeGameEvent(BossStatus{10752, 601, 600}))); // trop de vie
    CHECK_FALSE(decodeGameEvent(encodeGameEvent(BossHit{1, odyssee::kMaxPlayers, BossHitKind::Armor, 1})));
    CHECK_FALSE(decodeGameEvent(encodeGameEvent(ArenaState{odyssee::net::kMaxBossSpecies + 1, true, {}, 0, 1, 0, 1})));
    CHECK_FALSE(decodeGameEvent(encodeGameEvent(WeaponFired{odyssee::kMaxPlayers, 1})));
    CHECK_FALSE(decodeGameEvent(encodeGameEvent(WeaponReload{odyssee::kMaxPlayers, 1, 1})));
    CHECK_FALSE(decodeGameEvent(
        encodeGameEvent(AnimalHit{11264, 0, static_cast<AnimalHitKind>(9), 1})));
}

TEST_CASE("GameEvents : postes et coffres") {
    const std::vector<GameEvent> events{
        UseStation{10241}, UseStation{0}, MoveChestItem{3, 54},
        ChestContents{10241, {{4, 12}, {0, 0}, {7, 1}}}, ChestContents{},
        StationNotice{2, StationOutcome::Placed}, StationNotice{7, StationOutcome::RestSet},
        PlayerCrafting{3, 12, 300}};
    for (const GameEvent& event : events) {
        auto bytes = encodeGameEvent(event);
        const auto decoded = decodeGameEvent(bytes);
        REQUIRE(decoded);
        CHECK(*decoded == event);
        bytes.pop_back(); // tronqué
        CHECK_FALSE(decodeGameEvent(bytes));
    }
    CHECK_FALSE(decodeGameEvent(encodeGameEvent(PlayerCrafting{odyssee::kMaxPlayers, 0, 1})));
    CHECK_FALSE(decodeGameEvent(encodeGameEvent(MoveChestItem{0, 55}))); // au-delà du coffre
    CHECK_FALSE(decodeGameEvent(encodeGameEvent(ChestContents{10241, {}})));
    CHECK_FALSE(decodeGameEvent(encodeGameEvent(ChestContents{0, {{1, 1}}})));
    CHECK_FALSE(decodeGameEvent(encodeGameEvent(ChestContents{1, {{3, 0}}}))); // objet sans quantité
    CHECK_FALSE(decodeGameEvent(encodeGameEvent(
        ChestContents{1, std::vector<odyssee::net::InventorySlot>(31)})));
    CHECK_FALSE(decodeGameEvent(encodeGameEvent(StationNotice{2, static_cast<StationOutcome>(10)})));
}

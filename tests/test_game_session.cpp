// Test d'intégration de la partie : le vrai ConnectionService, le vrai GameWorld et de vrais
// clients sur la machine locale. Les clients se connectent, envoient leurs inputs à chaque tick
// et reçoivent l'état du monde (T026).
#include "ConnectionService.hpp"
#include "GameStep.hpp"
#include "HostOrders.hpp"
#include "GameWorld.hpp"
#include "Server.hpp"
#include "persistence/SaveStore.hpp"

#include "odyssee/client/InputHistory.hpp"
#include "odyssee/client/ServerLink.hpp"
#include "odyssee/core/Config.hpp"
#include "odyssee/data/Catalog.hpp"
#include "odyssee/net/GameEvents.hpp"
#include "odyssee/net/Quantize.hpp"
#include "odyssee/net/Session.hpp"
#include "odyssee/net/UdpSocket.hpp"
#include "odyssee/sim/Movement.hpp"

#include <doctest/doctest.h>

#include <algorithm>
#include <array>
#include <chrono>
#include <cstdlib>
#include <filesystem>
#include <optional>
#include <string>
#include <thread>
#include <utility>
#include <variant>
#include <vector>

using namespace odyssee;
using namespace odyssee::net;
using odyssee::server::ConnectionService;
using odyssee::server::GameWorld;
using namespace std::chrono_literals;

namespace {

using Clock = std::chrono::steady_clock;

/// Un joueur, avec le vrai lien client du jeu (client::ServerLink, celui du client de debug et du
/// extension Godot) : poignée de main, puis à chaque tick un lot de ses derniers inputs, et lecture
/// des snapshots.
struct GameClient {
    client::ServerLink link;
    float yawDegrees = 0.0f; ///< où regarde ce joueur
    Tick nextInputTick = 1;  ///< ticks du client (indépendants de ceux du serveur)
    client::InputHistory inputs;
    std::optional<Snapshot> latest; ///< snapshot le plus récent reçu

    GameClient(std::string name, std::uint16_t serverPort, std::string inviteCode = {})
        : link(*client::ServerLink::open(std::move(name), Address::loopback(serverPort),
                                         std::move(inviteCode))) {}

    void step(Clock::time_point now) {
        link.poll(now);
        if (link.connected()) {
            sendInputs(now);
        }
        for (auto& snapshot : link.takeSnapshots()) {
            if (!latest || snapshot.serverTick > latest->serverTick) {
                latest = std::move(snapshot); // un snapshot plus vieux arrivé en retard est ignoré
            }
        }
    }

    void sendInputs(Clock::time_point now) {
        InputCommand command;
        command.moveForward = quantizeAxis(1.0f);
        command.yaw = quantizeYaw(yawDegrees);
        inputs.record(nextInputTick++, command);
        link.sendInputs(inputs.recentBatch(), now);
    }

    [[nodiscard]] const EntityState* entity(EntityId id) const {
        if (!latest) {
            return nullptr;
        }
        const auto it = std::find_if(latest->entities.begin(), latest->entities.end(),
                                     [id](const EntityState& e) { return e.id == id; });
        return it == latest->entities.end() ? nullptr : &*it;
    }
};

/// Le serveur et ses clients avancent ensemble, tick par tick (temps simulé, vrais sockets).
struct Match {
    ConnectionService service;
    GameWorld world;
    Tick serverTick = 0;
    bool paused = false;
    Clock::time_point now = Clock::now();

    explicit Match(NetworkConditions network = {}, ConnectionService::Limits limits = {})
        : service(*UdpSocket::open(), 4321, network, limits) {}

    template <typename Done> void runUntil(std::vector<GameClient*> clients, Done done) {
        for (int i = 0; i < 300 && !done(); ++i) {
            for (GameClient* client : clients) {
                client->step(now);
            }
            std::this_thread::sleep_for(1ms); // laisse les paquets arriver
            server::stepGame(service, world, ++serverTick, now, paused);
            std::this_thread::sleep_for(1ms);
            now += kTickDuration;
        }
    }

    void connect(GameClient& client) {
        client.link.connect(now);
        runUntil({&client}, [&] { return client.link.connected(); });
        REQUIRE(client.link.connected());
    }
};

} // namespace

TEST_CASE("Partie : deux joueurs se voient et le serveur applique leurs inputs") {
    Match match;
    GameClient ana("Ana", match.service.port());
    GameClient bilal("Bilal", match.service.port());
    ana.yawDegrees = 90.0f;
    bilal.yawDegrees = 180.0f;

    match.connect(ana);
    match.connect(bilal);
    const auto bilalId = *bilal.link.playerId();

    // Ana voit Bilal regarder vers 180°, et le serveur a appliqué ses propres inputs récents.
    match.runUntil({&ana, &bilal}, [&] {
        const auto* seen = ana.entity(bilalId);
        return seen && seen->yaw == quantizeYaw(180.0f) && ana.latest->lastProcessedInput > 10;
    });

    REQUIRE(ana.latest.has_value());
    CHECK(ana.latest->entities.size() == 2);
    REQUIRE(ana.entity(bilalId) != nullptr);
    CHECK(ana.entity(bilalId)->yaw == quantizeYaw(180.0f));
    CHECK(ana.latest->lastProcessedInput > 10);
    CHECK(ana.latest->lastProcessedInput < ana.nextInputTick);
    CHECK(match.world.playerCount() == 2);

    // Le client a mesuré l'aller-retour, et personne n'a eu besoin de KeepAlive pour rester.
    REQUIRE(ana.link.session().has_value());
    CHECK(ana.link.session()->roundTripTime().has_value());
    CHECK(ana.link.connected());
}

TEST_CASE("Partie : le serveur déplace le joueur selon ses inputs (simulation partagée)") {
    Match match;
    GameClient ana("Ana", match.service.port());
    ana.yawDegrees = 90.0f; // avance vers le sud (+y)
    match.connect(ana);
    const auto id = *ana.link.playerId();

    match.runUntil({&ana}, [&] { return ana.entity(id) != nullptr; });
    REQUIRE(ana.entity(id) != nullptr);
    const auto start = ana.entity(id)->position;

    match.runUntil({&ana}, [&] { return ana.latest->lastProcessedInput > 60; });
    const auto* now = ana.entity(id);
    REQUIRE(now != nullptr);

    // ~3 s de marche à 3,5 m/s : plusieurs mètres vers le sud, ni à l'est, ni en hauteur.
    CHECK(now->position[1] - start[1] > quantizePosition(5.0f));
    CHECK(std::abs(now->position[0] - start[0]) < quantizePosition(0.1f));
    CHECK(now->position[2] == start[2]);
    CHECK(ana.latest->self.velocity[1] == sim::kDefaultTuning.walkSpeed);
    CHECK(ana.latest->self.stamina == sim::kDefaultTuning.maxStamina);
}

TEST_CASE("Partie : en pause, le monde s'arrête mais le joueur reste connecté, puis tout reprend") {
    Match match;
    GameClient ana("Ana", match.service.port());
    ana.yawDegrees = 90.0f;
    match.connect(ana);
    const auto id = *ana.link.playerId();
    match.runUntil({&ana}, [&] { return ana.latest && ana.latest->lastProcessedInput > 10; });

    match.paused = true;
    const Tick pausedAt = match.serverTick;
    match.runUntil({&ana}, [&] { return match.serverTick > pausedAt + 5; }); // les paquets en route arrivent
    const auto held = ana.entity(id)->position;
    match.runUntil({&ana}, [&] { return match.serverTick > pausedAt + 60; });
    CHECK(ana.link.connected());
    CHECK(ana.latest->serverTick > pausedAt + 40);
    CHECK(ana.entity(id)->position == held);

    match.paused = false;
    match.runUntil({&ana}, [&] { return match.serverTick > pausedAt + 90; });
    CHECK(ana.entity(id)->position[1] > held[1]);
}

TEST_CASE("Partie : le jeu qui a lancé le serveur le met en pause et demande une sauvegarde") {
    server::Server hosted(0);
    CHECK(server::applyHostOrder(hosted, "pause"));
    CHECK(hosted.isPaused());
    CHECK(server::applyHostOrder(hosted, "resume"));
    CHECK_FALSE(hosted.isPaused());
    CHECK(server::applyHostOrder(hosted, "save"));
    CHECK(hosted.isSaveAsked());
    CHECK_FALSE(server::applyHostOrder(hosted, "effacer"));
}

TEST_CASE("Partie : un joueur qui part disparaît des snapshots des autres") {
    Match match;
    GameClient ana("Ana", match.service.port());
    GameClient bilal("Bilal", match.service.port());
    match.connect(ana);
    match.connect(bilal);
    const auto bilalId = *bilal.link.playerId();
    match.runUntil({&ana, &bilal}, [&] { return ana.entity(bilalId) != nullptr; });
    REQUIRE(ana.entity(bilalId) != nullptr);

    bilal.link.disconnect();
    match.runUntil({&ana, &bilal}, [&] { return ana.latest->entities.size() == 1; });

    CHECK(ana.entity(bilalId) == nullptr);
    CHECK(match.service.playerCount() == 1);
    CHECK(match.world.playerCount() == 1);
}

TEST_CASE("Partie : l'état continue d'arriver sous un mauvais réseau côté serveur") {
    Match match(NetworkConditions{60ms, 20ms, 20.0, 5.0});
    GameClient ana("Ana", match.service.port());
    ana.yawDegrees = 270.0f;
    match.connect(ana);

    match.runUntil({&ana}, [&] { return ana.latest && ana.latest->lastProcessedInput > 40; });

    REQUIRE(ana.latest.has_value());
    CHECK(ana.latest->lastProcessedInput > 40);
    REQUIRE(ana.entity(*ana.link.playerId()) != nullptr);
    CHECK(ana.entity(*ana.link.playerId())->yaw == quantizeYaw(270.0f));
    CHECK(match.service.session(*ana.link.playerId())->stats().packetsReceived > 40);
}

TEST_CASE("Partie : un paquet de jeu d'un inconnu ne crée pas de joueur") {
    Match match;
    auto stranger = *UdpSocket::open();
    Session session;
    session.queueUnreliable(InputBatch{1, {InputCommand{}}});
    (void)stranger.send(Address::loopback(match.service.port()), session.buildPacket(match.now));

    match.runUntil({}, [] { return false; });
    CHECK(match.service.playerCount() == 0);
    CHECK(match.world.playerCount() == 0);
}

TEST_CASE("Partie : un serveur à code d'invitation refuse le mauvais code, accepte le bon") {
    ConnectionService::Limits limits;
    limits.registry.inviteCode = "ODY7KQ2";
    Match match({}, limits);
    const std::uint16_t port = match.service.port();

    GameClient intruder("Intrus", port, "ODY0000");
    intruder.link.connect(match.now);
    match.runUntil({&intruder}, [&] { return intruder.link.refuseReason().has_value(); });
    CHECK(intruder.link.refuseReason() == RefuseReason::WrongInviteCode);
    CHECK(intruder.link.state() == ConnectionState::Refused);

    GameClient friendly("Nadia", port, "ody-7kq2");
    match.connect(friendly);
    CHECK(match.service.playerCount() == 1);
}

TEST_CASE("Partie : l'inventaire arrive par le canal fiable, et le client peut le réorganiser") {
    Match match;
    auto loaded =
        data::Catalog::fromText("[item stick]\nname = Bâton\nstack = 40\ncategory = resource\n", "");
    REQUIRE(loaded.catalog);
    match.world.useCatalog(std::move(*loaded.catalog));

    GameClient nadia("Nadia", match.service.port());
    match.connect(nadia);
    std::vector<GameEvent> received;
    const auto collect = [&] {
        for (auto& event : nadia.link.takeEvents()) {
            received.push_back(std::move(event));
        }
        return !received.empty();
    };
    match.runUntil({&nadia}, collect);
    REQUIRE(!received.empty()); // inventaire vide envoyé à l'apparition
    CHECK(std::holds_alternative<InventoryContents>(received.back()));

    received.clear();
    CHECK(match.world.giveItem(0, data::ItemId{0}, 7) == 0);
    match.runUntil({&nadia}, collect);
    REQUIRE(!received.empty());
    CHECK(std::get<InventoryContents>(received.back()).slots[0] == InventorySlot{0, 7});

    received.clear();
    REQUIRE(nadia.link.sendEvent(MoveItem{0, 3}));
    match.runUntil({&nadia}, collect);
    REQUIRE(!received.empty());
    CHECK(std::get<InventoryContents>(received.back()).slots[3] == InventorySlot{0, 7});
    CHECK(match.world.inventoryOf(0)->slots[3].count == 7);
}

TEST_CASE("Redémarrage (T054) : arrêt, sauvegarde, nouveau serveur ; le joueur retrouve tout") {
    const auto base = (std::filesystem::temp_directory_path() / "odyssee_test_redemarrage.sqlite")
                          .string();
    std::error_code ignored;
    std::filesystem::remove(base, ignored);
    const auto catalog = [] {
        auto loaded = data::Catalog::fromText(
            "[item stick]\nname = Bâton\nstack = 40\ncategory = resource\n", "");
        REQUIRE(loaded.catalog);
        return std::move(*loaded.catalog);
    };

    std::array<std::int32_t, 3> leftAt{};
    {
        Match first;
        first.world.useCatalog(catalog());
        GameClient teo("Teo", first.service.port());
        first.connect(teo);
        CHECK(first.world.giveItem(0, data::ItemId{0}, 9) == 0);
        first.runUntil({&teo}, [&] { return teo.latest && teo.latest->lastProcessedInput > 20; });
        leftAt = first.world.motionOf(0)->position; // il a marché : loin du point d'apparition

        // Arrêt du serveur : sauvegarde du monde, comme Server::run le fait en sortant.
        auto store = server::SaveStore::open(base);
        REQUIRE(store);
        REQUIRE(store->store(first.world.save()));
    }

    Match second; // nouveau serveur, nouveau port, monde neuf repris de la base
    second.world.useCatalog(catalog());
    {
        auto store = server::SaveStore::open(base); // refermée avant l'effacement (Windows)
        REQUIRE(store);
        const auto save = store->load();
        REQUIRE(save);
        second.world.load(*save);
    }

    GameClient teo("Teo", second.service.port());
    teo.yawDegrees = 0.0f;
    second.connect(teo);
    std::optional<InventoryContents> inventory;
    second.runUntil({&teo}, [&] {
        for (auto& event : teo.link.takeEvents()) {
            if (auto* contents = std::get_if<InventoryContents>(&event)) {
                inventory = *contents;
            }
        }
        return inventory.has_value() && teo.latest.has_value();
    });
    REQUIRE(inventory);
    CHECK(inventory->slots[0] == InventorySlot{0, 9});
    REQUIRE(teo.latest);
    const EntityState* self = teo.entity(*teo.link.playerId());
    REQUIRE(self != nullptr);
    // Il repart d'où il était (à quelques pas près : il marche depuis sa reconnexion).
    const auto dx = std::abs(std::int64_t{self->position[0]} - leftAt[0]);
    const auto dy = std::abs(std::int64_t{self->position[1]} - leftAt[1]);
    CHECK(dx + dy < 10 * 256);
    std::filesystem::remove(base, ignored);
}

namespace {

/// Fait tourner `client` en temps réel (le vrai serveur avance seul, dans son fil) jusqu'à `done`,
/// 5 s au plus.
template <typename Done> void playFor(GameClient& client, Done done) {
    const auto deadline = Clock::now() + 5s;
    while (!done() && Clock::now() < deadline) {
        client.step(Clock::now());
        std::this_thread::sleep_for(5ms);
    }
}

/// Position de son propre joueur vue par le client.
std::optional<std::array<std::int32_t, 3>> ownPosition(const GameClient& client) {
    const auto id = client.link.playerId();
    const EntityState* self = id ? client.entity(*id) : nullptr;
    return self ? std::optional(self->position) : std::nullopt;
}

} // namespace

TEST_CASE("Redémarrage (T054) : le vrai serveur sauvegarde à l'arrêt et reprend au démarrage") {
    const auto base =
        (std::filesystem::temp_directory_path() / "odyssee_test_vrai_serveur.sqlite").string();
    std::error_code ignored;
    std::filesystem::remove(base, ignored);
    constexpr std::uint16_t kPort = 27941;

    std::array<std::int32_t, 3> leftAt{};
    {
        server::Server first(kPort);
        auto store = server::SaveStore::open(base);
        REQUIRE(store);
        first.saveTo(std::move(*store));
        std::thread running([&] { (void)first.run(); });

        GameClient mara("Mara", kPort);
        mara.link.connect(Clock::now());
        playFor(mara, [&] { return mara.latest && mara.latest->lastProcessedInput > 20; });
        first.stop(); // comme Ctrl+C : la boucle s'arrête, le monde est sauvegardé
        running.join();
        REQUIRE(ownPosition(mara));
        leftAt = *ownPosition(mara);
    }

    GameWorld world;
    {
        auto store = server::SaveStore::open(base); // refermée avant l'effacement (Windows)
        REQUIRE(store);
        const auto save = store->load();
        REQUIRE(save);
        REQUIRE(save->players.size() == 1);
        CHECK(save->players[0].name == "Mara");
        world.load(*save);
    }
    server::Server second(kPort, {}, std::move(world));
    std::thread running([&] { (void)second.run(); });
    GameClient mara("Mara", kPort);
    mara.yawDegrees = 180.0f; // elle repart dans l'autre sens : on la voit là où elle était
    mara.link.connect(Clock::now());
    std::optional<std::array<std::int32_t, 3>> seen;
    playFor(mara, [&] { return (seen = ownPosition(mara)).has_value(); });
    second.stop();
    running.join();

    REQUIRE(seen);
    const auto gap = std::abs(std::int64_t{(*seen)[0]} - leftAt[0]) +
                     std::abs(std::int64_t{(*seen)[1]} - leftAt[1]);
    CHECK(gap < 4 * 256); // à quelques pas près (elle a pu bouger depuis l'arrêt)
    std::filesystem::remove(base, ignored);
}

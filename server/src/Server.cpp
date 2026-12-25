#include "Server.hpp"

#include "ConnectionService.hpp"
#include "GameStep.hpp"

#include "odyssee/core/Config.hpp"
#include "odyssee/core/Log.hpp"
#include "odyssee/net/InviteCode.hpp"
#include "odyssee/net/UdpSocket.hpp"

#include <thread>
#include <utility>

namespace odyssee::server {

namespace {

constexpr log::Logger kLog{"server"};

/// Ticks joués d'affilée, au plus, pour rattraper un retard (250 ms) : le reste est sauté.
constexpr int kMaxCatchUpTicks = 5;

} // namespace

Server::Server(std::uint16_t port, net::NetworkConditions network, GameWorld world,
               std::string inviteCode)
    : _port(port), _network(network), _world(std::move(world)),
      _inviteCode(net::normalizeInviteCode(inviteCode)) {}

bool Server::run() {
    auto socket = net::UdpSocket::open(_port);
    if (!socket) {
        kLog.error("impossible d'ouvrir le port UDP {} : le serveur ne peut pas démarrer", _port);
        return false;
    }

    ConnectionLimits limits;
    limits.registry.inviteCode = _inviteCode;
    limits.registry.worldFingerprint = _world.worldFingerprint();
    // Secret des défis de connexion : imprévisible, tiré une fois au démarrage.
    ConnectionService connections(std::move(*socket), SipKey::random(), _network, limits);
    kLog.info("Odyssée v{} — port {}, {} ticks/s, {} joueurs max, {}", ODYSSEE_VERSION_STRING,
              _port, kTickRate, kMaxPlayers,
              _inviteCode.empty() ? "ouvert à tous" : "code d'invitation exigé");
    if (!_network.isPerfect()) {
        kLog.warn("simulation réseau active : {} ms ± {} ms, {} % de pertes, {} % de doublons",
                  _network.latency.count(), _network.jitter.count(), _network.lossPercent,
                  _network.duplicatePercent);
    }

    loop(connections);

    saveWorld(); // avant de déconnecter : les joueurs encore là sont sauvegardés avec le reste
    connections.shutdown();
    return true;
}

void Server::loop(ConnectionService& connections) {
    _running = true;
    std::uint64_t tickIndex = 0;
    auto nextTick = Clock::now();

    // Boucle à pas fixe : la simulation avance toujours de kTickDuration, quel que soit
    // le temps réel écoulé. Si le serveur prend du retard, il rattrape les ticks manqués —
    // mais pas sans limite : après une longue pause (machine suspendue, surcharge), enchaîner
    // des centaines de ticks d'un coup ne ferait que prolonger le retard.
    while (_running) {
        const auto now = Clock::now();
        int caughtUp = 0;
        while (nextTick <= now && _running && caughtUp < kMaxCatchUpTicks) {
            tick(connections, tickIndex++, now);
            nextTick += kTickDuration;
            ++caughtUp;
        }
        if (nextTick <= now) {
            const auto skipped = (now - nextTick) / kTickDuration + 1;
            kLog.warn("serveur en retard : {} tick(s) sautés", skipped);
            nextTick += skipped * kTickDuration;
        }
        waitUntil(connections, nextTick);
    }

    kLog.info("Arrêt après {} ticks.", tickIndex);
}

void Server::waitUntil(ConnectionService& connections, Clock::time_point nextTick) {
    // Avec la simulation réseau, des datagrammes retardés peuvent arriver à échéance entre deux
    // ticks : on se réveille pour eux, sinon leur délai serait arrondi au tick suivant (50 ms).
    while (true) {
        const auto due = connections.nextSimulatedDue();
        if (!due || *due >= nextTick) {
            break;
        }
        std::this_thread::sleep_until(*due);
        connections.flushSimulated(Clock::now());
    }
    std::this_thread::sleep_until(nextTick);
}

void Server::tick(ConnectionService& connections, std::uint64_t tickIndex,
                  Clock::time_point now) {
    // Les ticks réseau sont sur 32 bits : 6 ans à 20 ticks/s avant de reboucler.
    stepGame(connections, _world, static_cast<net::Tick>(tickIndex), now, _paused);

    const bool autosave = tickIndex != 0 && tickIndex % kAutosaveTicks == 0 && !_paused;
    if (_saveAsked.exchange(false) || autosave) {
        saveWorld();
    }
    if (tickIndex % (kTickRate * 10) == 0) {
        kLog.debug("tick {} — {} joueur(s)", tickIndex, connections.playerCount());
    }
}

void Server::saveWorld() {
    if (!_store) {
        return;
    }
    const auto started = Clock::now();
    const WorldSave save = _world.save();
    if (!_store->store(save)) {
        kLog.error("sauvegarde du monde impossible : la précédente est gardée");
        return;
    }
    const auto took = std::chrono::duration_cast<std::chrono::milliseconds>(Clock::now() - started);
    kLog.info("monde sauvegardé : {} joueur(s), {} sac(s) ({} ms)", save.players.size(),
              save.bags.size(), took.count());
}

} // namespace odyssee::server

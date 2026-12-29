#pragma once

#include "GameWorld.hpp"
#include "persistence/SaveStore.hpp"

#include "odyssee/net/NetworkSimulator.hpp"

#include <atomic>
#include <chrono>
#include <cstdint>
#include <optional>
#include <string>

namespace odyssee::server {

class ConnectionService;

/// Serveur de jeu autoritaire. Il possède l'unique état de vérité du monde
/// et le fait avancer à pas de temps fixe (kTickRate ticks/seconde).
class Server {
  public:
    using Clock = std::chrono::steady_clock;

    /// `network` : mauvaises conditions réseau à simuler sur les envois (aucune par défaut).
    /// `world` : la carte et son point d'apparition (sol plat provisoire par défaut).
    /// `inviteCode` : code exigé des joueurs (T056) ; vide : serveur ouvert à tous.
    explicit Server(std::uint16_t port, net::NetworkConditions network = {}, GameWorld world = {},
                    std::string inviteCode = {});

    /// Ouvre le port UDP puis tourne jusqu'à stop(). Renvoie false si le port n'a pas pu être
    /// ouvert (déjà utilisé, droits insuffisants…).
    [[nodiscard]] bool run();
    void stop() { _running = false; }

    /// Suspend le monde (vraie pause du solo, docs/GAMEPLAY.md §5) : les joueurs restent
    /// connectés, mais plus rien n'avance. Sûr depuis un autre fil.
    void pause(bool paused) { _paused = paused; }
    [[nodiscard]] bool isPaused() const { return _paused; }

    /// Demande une sauvegarde au prochain tick. Sûr depuis un autre fil.
    void askSave() { _saveAsked = true; }
    [[nodiscard]] bool isSaveAsked() const { return _saveAsked; }

    /// Sauvegarde le monde dans `store` (T053) toutes les kAutosaveTicks et à l'arrêt.
    void saveTo(SaveStore store) { _store.emplace(std::move(store)); }

    /// Ticks entre deux sauvegardes automatiques (5 minutes, docs/GAMEPLAY.md §5).
    static constexpr std::uint64_t kAutosaveTicks = std::uint64_t{kTickRate} * 300;

  private:
    void loop(ConnectionService& connections);
    void tick(ConnectionService& connections, std::uint64_t tickIndex, Clock::time_point now);
    static void waitUntil(ConnectionService& connections, Clock::time_point nextTick);
    void saveWorld();

    std::uint16_t _port;
    net::NetworkConditions _network;
    GameWorld _world;
    std::string _inviteCode; ///< normalisé ; vide : pas de code exigé
    std::atomic<bool> _running{false};
    std::atomic<bool> _paused{false};
    std::atomic<bool> _saveAsked{false};
    std::optional<SaveStore> _store; ///< sans : rien n'est sauvegardé
};

} // namespace odyssee::server

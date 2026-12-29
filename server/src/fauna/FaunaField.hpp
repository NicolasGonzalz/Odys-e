#pragma once

#include "fauna/Animal.hpp"

#include "odyssee/data/CreatureCatalog.hpp"
#include "odyssee/world/WorldFile.hpp"

#include <array>
#include <cstdint>
#include <memory>
#include <random>
#include <span>
#include <string_view>
#include <vector>

namespace odyssee::server {

/// Le territoire d'un troupeau (marqueur MarkerKind::Herd de la carte).
struct Herd {
    const data::CreatureDef* kind = nullptr;
    Spot home;
    bool caged = false;            ///< bête de la zone 5 qui n'arrive ici qu'une fois la muraille tombée
    bool awake = false;            ///< quelqu'un est assez près : ses animaux existent
    std::uint8_t size = 0;         ///< combien ils sont quand le troupeau est au complet
    std::uint8_t missing = 0;      ///< tués, pas encore remplacés
    std::uint32_t renewTicks = 0;  ///< avant le prochain remplaçant
    std::vector<Animal> animals;   ///< vivants et carcasses, quand il est éveillé
};

/// Tous les animaux du monde. Un troupeau n'existe que si un joueur est dans les parages : la carte
/// peut en porter des centaines sans coûter de calcul. Tués, ils reviennent peu à peu.
class FaunaField {
  public:
    static constexpr double kWakeRadius = 165.0;  ///< plus loin que ce que montrent les snapshots
    static constexpr double kSleepRadius = 200.0;
    static constexpr double kSnapshotRadius = 125.0;
    static constexpr std::size_t kMaxShown = 22; ///< animaux au plus dans un snapshot
    static constexpr std::uint32_t kRenewTicks = 8 * 60 * kTickRate;
    static constexpr std::uint32_t kCarcassTicks = 4 * 60 * kTickRate;

    /// Devant le nom d'un animal, sur la carte : son troupeau attend la chute de la muraille.
    static constexpr std::string_view kCagedPrefix = "libere/";

    /// La muraille de la zone 5 est-elle tombée ? Ses bêtes vivent alors partout.
    void setCagesOpen(bool open) { _cagesOpen = open; }

    /// Au démarrage : les espèces, et un troupeau par marqueur dont l'animal est connu. Renvoie
    /// combien de territoires sont peuplés.
    std::size_t populate(data::CreatureCatalog kinds, std::span<const world::Marker> territories);

    /// Un tick : éveille ou endort les troupeaux, puis fait vivre chaque animal. Renvoie les coups
    /// portés aux joueurs, avec leur auteur.
    struct Bite {
        Blow blow;
        Spot from;
    };
    [[nodiscard]] std::vector<Bite> step(std::span<const Fighter> fighters, const sim::Terrain& terrain,
                                         bool night = false);

    /// Un coup de feu : ceux qui l'entendent fuient, ou viennent voir (docs/COMBAT.md).
    void hearShot(const Spot& from, net::PlayerId shooter);

    /// Blesse un animal ; faux s'il en est mort. Son troupeau réagit avec lui.
    bool hurt(Herd& herd, Animal& animal, std::int32_t damage, const Fighter& by);

    /// Les espèces, dans l'ordre de data/creatures.txt.
    [[nodiscard]] std::span<const data::CreatureDef> kinds() const {
        return _kinds ? _kinds->creatures() : std::span<const data::CreatureDef>{};
    }
    [[nodiscard]] std::vector<Herd>& herds() { return _herds; }
    [[nodiscard]] const std::vector<Herd>& herds() const { return _herds; }

    /// Ajoute à `entities` les animaux proches de `around`, du plus proche au plus lointain.
    void appendNearby(const std::array<std::int32_t, 3>& around,
                      std::vector<net::EntityState>& entities, std::size_t limit) const;

  private:
    void wake(Herd& herd, const sim::Terrain& terrain);
    static void sleep(Herd& herd);
    void renew(Herd& herd, std::span<const Fighter> fighters, const sim::Terrain& terrain);
    void addAnimal(Herd& herd, const sim::Terrain& terrain);
    static void shareTarget(Herd& herd);

    std::unique_ptr<const data::CreatureCatalog> _kinds; ///< adresse fixe : les animaux pointent dedans
    std::vector<Herd> _herds;
    bool _cagesOpen = false;
    std::uint16_t _nextId = 0;
    std::minstd_rand _dice{20261225};
};

} // namespace odyssee::server

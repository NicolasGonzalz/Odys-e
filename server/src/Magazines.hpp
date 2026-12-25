#pragma once

// Les chargeurs des armes d'un joueur (docs/COMBAT.md) : ce qui est tiré, et le rechargement en cours.

#include "odyssee/data/ItemDef.hpp"

#include <cstdint>
#include <map>
#include <optional>

namespace odyssee::server {

/// Les munitions restent dans l'inventaire jusqu'au tir : un chargeur ne compte que les tirs faits
/// depuis le dernier rechargement. Rien ne se perd donc en changeant d'arme.
struct Magazines {
    std::map<std::uint16_t, std::uint8_t> spent; ///< par arme (ItemId) ; absente : chargeur plein
    std::optional<data::ItemId> reloading;
    std::uint32_t ticksLeft = 0;
};

enum class ReloadStep : std::uint8_t {
    Idle,    ///< rien à recharger : l'arme peut servir
    Started, ///< commence à ce tick
    Busy,
    Done, ///< vient de finir
};

[[nodiscard]] std::uint32_t reloadTicksOf(const data::AttackDef& attack);

/// Compte un tir de cette arme.
void spendRound(Magazines& magazines, const data::ItemDef& weapon);

[[nodiscard]] bool isMagazineEmpty(const Magazines& magazines, const data::ItemDef& weapon);

/// Avance d'un tick le rechargement de l'objet tenu (`held`, ou nullptr). Il commence seul quand le
/// chargeur est vide, ou si le joueur le demande (`asked`), s'il a de quoi (`ammo` en réserve) ;
/// tenir autre chose l'interrompt.
ReloadStep stepReload(Magazines& magazines, const data::ItemDef* held, bool asked,
                      std::uint32_t ammo);

} // namespace odyssee::server

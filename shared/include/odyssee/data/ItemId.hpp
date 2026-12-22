#pragma once

#include <compare>
#include <cstdint>

namespace odyssee::data {

/// Objet du jeu, désigné par un indice compact attribué au chargement (ordre du fichier) : c'est
/// lui qui circulera dans la simulation et sur le réseau. L'identifiant texte (`wood_log`) reste
/// la référence stable entre fichiers, sauvegardes et client Unreal.
struct ItemId {
    std::uint16_t value = 0;

    friend auto operator<=>(const ItemId&, const ItemId&) = default;
};

} // namespace odyssee::data

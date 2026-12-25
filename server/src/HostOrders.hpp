#pragma once

#include "Server.hpp"

#include <string_view>

namespace odyssee::server {

/// Un ordre du jeu qui a lancé ce serveur (solo, ou partie hébergée) : « pause », « resume » ou
/// « save ». Faux si l'ordre est inconnu.
bool applyHostOrder(Server& server, std::string_view order);

/// Lit ces ordres, un par ligne, sur l'entrée standard, et demande l'arrêt propre du serveur quand
/// elle se ferme : le jeu s'est fermé. Lit sur un fil à part, qui ne fait que ça ; `server` doit
/// vivre jusqu'à la fin du programme.
void obeyHostOnStdin(Server& server);

} // namespace odyssee::server

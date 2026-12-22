#pragma once

#include "Server.hpp"

namespace odyssee::server {

/// Demande l'arrêt propre de `server` à la réception de SIGINT (Ctrl+C) ou SIGTERM (systemd).
/// `server` doit vivre jusqu'à la fin du programme.
void stopOnShutdownSignals(Server& server);

/// Demande l'arrêt propre de `server` quand son entrée standard se ferme (fin de fichier) : le
/// jeu qui l'a lancé (solo) s'est fermé. Lit l'entrée sur un fil à part, qui ne fait que ça.
void stopWhenStdinCloses(Server& server);

} // namespace odyssee::server

#include "HostOrders.hpp"

#include "odyssee/core/Log.hpp"

#include <iostream>
#include <string>
#include <thread>

namespace odyssee::server {

namespace {

constexpr log::Logger kLog{"server"};

} // namespace

bool applyHostOrder(Server& server, std::string_view order) {
    if (order == "pause" || order == "resume") {
        server.pause(order == "pause");
        return true;
    }
    if (order == "save") {
        server.askSave();
        return true;
    }
    return false;
}

void obeyHostOnStdin(Server& server) {
    // Les ordres et l'arrêt ne font qu'écrire des booléens atomiques : sûr depuis un autre fil.
    std::thread([&server] {
        std::string order;
        while (std::getline(std::cin, order)) {
            if (!applyHostOrder(server, order)) {
                kLog.warn("ordre inconnu sur l'entrée standard");
            }
        }
        server.stop();
    }).detach();
}

} // namespace odyssee::server

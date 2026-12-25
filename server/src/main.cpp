// Point d'entrée du serveur : lit les options, prépare le serveur, puis le lance.
#include "CatalogLoading.hpp"
#include "CommandLine.hpp"
#include "CreatureLoading.hpp"
#include "HostOrders.hpp"
#include "ResourceLoading.hpp"
#include "Server.hpp"
#include "StoryLoading.hpp"
#include "ShutdownSignals.hpp"
#include "WorldLoading.hpp"

#include "odyssee/core/Log.hpp"

#include <cstdlib>
#include <iostream>
#include <optional>
#include <string_view>
#include <utility>
#include <vector>

namespace {

/// La carte demandée, ou le sol plat provisoire si aucune ne l'est. std::nullopt si la carte
/// demandée n'a pas pu être chargée (la raison est dans le journal).
std::optional<odyssee::server::GameWorld> prepareWorld(const odyssee::server::Options& options) {
    if (options.worldPath.empty()) {
        return odyssee::server::GameWorld{};
    }
    return odyssee::server::loadGameWorld(options.worldPath);
}

} // namespace

int main(int argc, char** argv) {
    using namespace odyssee;

    const std::vector<std::string_view> args(argv + 1, argv + argc);
    const auto options = server::parseCommandLine(args);
    if (!options) {
        std::cerr << server::usage(argv[0]);
        return EXIT_FAILURE;
    }

    if (options->verbose) {
        log::setLevel(log::Level::Debug);
    }

    auto world = prepareWorld(*options);
    if (!world) {
        return EXIT_FAILURE;
    }
    const std::string dataDir = server::findDataDir(options->dataDir, argv[0]);
    auto catalog = server::loadCatalog(dataDir);
    if (!catalog) {
        return EXIT_FAILURE;
    }
    world->useCatalog(std::move(*catalog));
    world->setStartingItems({"canteen"}); // on sort de sa capsule avec sa gourde

    // Sans carte, une douzaine de ressources sur le sol plat, autour du point d'apparition.
    const auto& scatter =
        options->worldPath.empty() ? server::kProvisionalScatter : server::kMapScatter;
    if (!server::populateResources(*world, dataDir, scatter)) {
        return EXIT_FAILURE;
    }

    if (!server::populateAnimals(*world, dataDir)) {
        return EXIT_FAILURE;
    }

    if (!server::tellStory(*world, dataDir)) { // T049 : survivants et indices
        return EXIT_FAILURE;
    }
    if (options->trial) {
        world->startTrialAt((*options->trial)[0], (*options->trial)[1]);
        world->startTrialQuest(options->trialQuest);
        if (options->trialHour) {
            auto sky = world->sky();
            sky.clock.tick = *options->trialHour * odyssee::sim::kTicksPerHour;
            world->setSky(sky);
        }
    }

    // T053 : la sauvegarde du monde, reprise avant d'accueillir les joueurs.
    std::optional<server::SaveStore> store;
    if (!options->savePath.empty()) {
        store = server::SaveStore::open(options->savePath);
        const auto save = store ? store->load() : std::nullopt;
        if (!save) {
            return EXIT_FAILURE; // base illisible : on ne l'écrase pas (la raison est au journal)
        }
        world->load(*save);
    }
    server::Server gameServer(options->port, options->network, std::move(*world),
                              options->inviteCode);
    if (store) {
        gameServer.saveTo(std::move(*store));
    }
    server::stopOnShutdownSignals(gameServer);
    if (options->stopOnStdinClose) {
        server::obeyHostOnStdin(gameServer);
    }
    return gameServer.run() ? EXIT_SUCCESS : EXIT_FAILURE;
}

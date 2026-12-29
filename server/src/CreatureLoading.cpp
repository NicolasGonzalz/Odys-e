#include "CreatureLoading.hpp"

#include "odyssee/core/Log.hpp"
#include "odyssee/data/CreatureCatalog.hpp"

#include <filesystem>
#include <system_error>
#include <utility>

namespace odyssee::server {

namespace {

constexpr log::Logger kLog{"server"};

} // namespace

bool populateAnimals(GameWorld& world, const std::string& dataDir) {
    const std::string dir = dataDir.empty() ? "data" : dataDir;
    std::error_code error;
    if (!std::filesystem::is_regular_file(dir + "/creatures.txt", error)) {
        kLog.warn("pas de « {}/creatures.txt » : monde sans animaux", dir);
        return true;
    }
    data::CreatureCatalogResult kinds = data::CreatureCatalog::fromDirectory(dir, world.catalog());
    if (!kinds.catalog) {
        kLog.error("données non chargées : {}", kinds.error->describe());
        return false;
    }
    kLog.info("{} territoires d'animaux", world.addAnimals(std::move(*kinds.catalog)));
    return true;
}

} // namespace odyssee::server

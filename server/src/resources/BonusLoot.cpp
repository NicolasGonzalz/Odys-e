#include "resources/BonusLoot.hpp"

namespace odyssee::server {

std::vector<Harvest> rollBonuses(const data::ResourceDef& type, SeededRandom& random) {
    std::vector<Harvest> found;
    for (const data::ResourceBonus& bonus : type.bonuses) {
        if (random.below(100) < bonus.chancePercent) {
            found.push_back(Harvest{bonus.stack.item, bonus.stack.count});
        }
    }
    return found;
}

} // namespace odyssee::server

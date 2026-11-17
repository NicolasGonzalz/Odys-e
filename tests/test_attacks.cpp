// Coups des armes et des outils (data/items.txt, docs/COMBAT.md).
#include "odyssee/data/Catalog.hpp"

#include <doctest/doctest.h>

#include <string>
#include <string_view>

using namespace odyssee::data;

namespace {

const std::string kDataDir = std::string(ODYSSEE_SOURCE_DIR) + "/data";

/// Un arc (avec ces lignes de coup) puis sa flèche. Lignes : 1 en-tête, 2 à 4 nom, pile, catégorie.
std::string bowWith(std::string_view attackLines, std::string_view category = "weapon") {
    return "[item bow]\nname = Arc\nstack = 1\ncategory = " + std::string(category) + "\n" +
           std::string(attackLines) +
           "\n[item arrow]\nname = Flèche\nstack = 30\ncategory = ammo\n";
}

constexpr std::string_view kBowAttack =
    "damage = 22\ndamage_type = pierce\nreach = 40\ncooldown = 1.25\nammo = arrow\n";

std::size_t errorLine(const std::string& items) {
    const CatalogResult result = Catalog::fromText(items, "");
    REQUIRE_FALSE(result.catalog.has_value());
    REQUIRE(result.error.has_value());
    return result.error->line;
}

} // namespace

TEST_CASE("Coups : le vrai data/items.txt classe chaque arme par type de dégâts") {
    const CatalogResult result = Catalog::fromDirectory(kDataDir);
    REQUIRE_MESSAGE(result.catalog, (result.error ? result.error->describe() : ""));
    const Catalog& catalog = *result.catalog;
    const auto itemNamed = [&](std::string_view key) {
        const auto id = catalog.findItem(key);
        return id ? catalog.item(*id) : nullptr;
    };
    const auto attack = [&](std::string_view key) { return attackWith(itemNamed(key)); };

    CHECK(attack("stone_axe").type == DamageType::Slash);
    CHECK(attack("crowbar").type == DamageType::Blunt);
    CHECK(attack("spear").reachCm == 280);
    CHECK(attack("bow").ammo == catalog.findItem("arrow"));
    CHECK(attack("shotgun").pellets == 8);
    CHECK(attack("pistol").type == DamageType::Bullet);
    CHECK(attack("hammer") == kBareHands); // le marteau construit, il ne frappe pas
    CHECK(attackWith(nullptr) == kBareHands);
    for (const ItemDef& item : catalog.items()) {
        if (item.category == ItemCategory::Weapon) {
            CHECK_MESSAGE(item.attack.has_value(), item.key); // toute arme a son coup
        }
    }
}

TEST_CASE("Coups : un arc et sa flèche, lus entièrement") {
    const CatalogResult result = Catalog::fromText(bowWith(kBowAttack), "");
    REQUIRE_MESSAGE(result.catalog, (result.error ? result.error->describe() : ""));
    const Catalog& catalog = *result.catalog;
    const AttackDef& bow = attackWith(catalog.item(*catalog.findItem("bow")));
    CHECK(bow.damage == 22);
    CHECK(bow.type == DamageType::Pierce);
    CHECK(bow.reachCm == 4000);
    CHECK(bow.cooldownMs == 1250);
    CHECK(bow.pellets == 1);
    CHECK(bow.ammo == catalog.findItem("arrow")); // définie après l'arc
}

TEST_CASE("Coups : erreurs, avec leur ligne") {
    const std::string valid(kBowAttack);
    const auto replaced = [&](std::string_view from, std::string_view to) {
        std::string text = valid;
        text.replace(text.find(from), from.size(), to);
        return bowWith(text);
    };
    CHECK(errorLine(replaced("damage = 22", "damage = 0")) == 5);
    CHECK(errorLine(replaced("pierce", "fire")) == 6);
    CHECK(errorLine(replaced("reach = 40", "reach = 2,5")) == 7);
    CHECK(errorLine(replaced("reach = 40", "reach = 2.555")) == 7);
    CHECK(errorLine(replaced("reach = 40", "reach = 101")) == 7);
    CHECK(errorLine(replaced("cooldown = 1.25", "cooldown = 0")) == 8);
    CHECK(errorLine(replaced("ammo = arrow", "ammo = bow")) == 9);    // pas une munition
    CHECK(errorLine(replaced("ammo = arrow", "ammo = rocket")) == 9); // inconnue
    CHECK(errorLine(replaced("reach = 40\n", "")) == 1);              // coup incomplet
    CHECK(errorLine(bowWith(kBowAttack, "resource")) == 5);           // une ressource ne frappe pas
    CHECK(errorLine(bowWith(valid + "pellets = 17\n")) == 10);
}

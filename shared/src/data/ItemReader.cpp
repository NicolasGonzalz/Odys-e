#include "ItemReader.hpp"

#include "AttackReader.hpp"
#include "DataValues.hpp"

#include <array>
#include <cstdint>
#include <limits>
#include <tuple>
#include <utility>

namespace odyssee::data {

namespace {

static_assert(kMaxBlocks <= std::numeric_limits<std::uint16_t>::max(),
              "chaque objet doit tenir dans un ItemId sur 16 bits");

constexpr std::array<std::string_view, 21> kAllowedKeys{
    "name", "stack", "category", "model", "eat", "drink", "heal", "hurt",
    "warmth", "filter", "mask", "leaves", "fill", // puis le coup : kAttackKeys
    "damage", "reach", "cooldown", "damage_type", "pellets", "ammo", "magazine", "reload"};
constexpr std::array<std::string_view, 3> kRequiredKeys{"name", "stack", "category"};

/// Lit un bloc dont les clés sont déjà vérifiées. Erreur, ou nullopt si `item` est rempli.
class ItemBlockReader {
  public:
    ItemBlockReader(const DataBlock& block, std::string_view file) : _block(block), _file(file) {}

    std::optional<DataError> read(ItemDef& item, const DataField*& ammo) const {
        if (auto error = readName(item)) {
            return error;
        }
        if (auto error = readStack(item)) {
            return error;
        }
        if (auto error = readCategory(item)) {
            return error;
        }
        if (auto error = readNourishment(item)) {
            return error;
        }
        if (auto error = readProtection(item)) {
            return error;
        }
        if (auto error = readAttack(_block, _file, item, ammo)) {
            return error;
        }
        return readModel(item);
    }

  private:
    std::optional<DataError> readName(ItemDef& item) const {
        const DataField& field = *findField(_block, "name");
        if (field.value.size() > kMaxNameLength) {
            return fail(field,
                        "nom trop long (maximum " + std::to_string(kMaxNameLength) + " octets)");
        }
        item.name = std::string(field.value);
        return std::nullopt;
    }

    std::optional<DataError> readStack(ItemDef& item) const {
        const DataField& field = *findField(_block, "stack");
        const auto stack = parseNumber(field.value, 1, kMaxStackSize);
        if (!stack) {
            return fail(field, "pile max " + quoted(field.value) + " invalide : entier de 1 à " +
                                   std::to_string(kMaxStackSize) + " attendu");
        }
        item.maxStack = static_cast<std::uint16_t>(*stack);
        return std::nullopt;
    }

    std::optional<DataError> readCategory(ItemDef& item) const {
        const DataField& field = *findField(_block, "category");
        const auto category = parseItemCategory(field.value);
        if (!category) {
            return fail(field, "catégorie inconnue " + quoted(field.value) +
                                   " (resource, tool, weapon, ammo, station, consumable, "
                                   "equipment)");
        }
        item.category = *category;
        return std::nullopt;
    }

    /// `eat`, `drink`, `heal` et `hurt` : de 0 à 100, pour les consommables et l'équipement.
    std::optional<DataError> readNourishment(ItemDef& item) const {
        for (const auto& [key, target] : {std::pair{"eat", &item.eat}, std::pair{"drink", &item.drink},
                                          std::pair{"heal", &item.heal}, std::pair{"hurt", &item.hurt}}) {
            const DataField* field = findField(_block, key);
            if (field == nullptr) {
                continue;
            }
            const auto value = parseNumber(field->value, 0, 100);
            if (!value) {
                return fail(*field, std::string(key) + " " + quoted(field->value) +
                                        " invalide : entier de 0 à 100 attendu");
            }
            if (item.category != ItemCategory::Consumable &&
                item.category != ItemCategory::Equipment) {
                return fail(*field, std::string(key) +
                                        " réservé aux objets « consumable » ou « equipment »");
            }
            *target = static_cast<std::uint8_t>(*value);
        }
        return std::nullopt;
    }

    /// `warmth` (vêtement), `filter` (cartouche) et `mask` (0 ou 1).
    std::optional<DataError> readProtection(ItemDef& item) const {
        std::uint8_t mask = 0;
        for (const auto& [key, most, target] :
             {std::tuple{"warmth", 40U, &item.warmth}, std::tuple{"filter", 100U, &item.filter},
              std::tuple{"mask", 1U, &mask}}) {
            const DataField* field = findField(_block, key);
            if (field == nullptr) {
                continue;
            }
            const auto value = parseNumber(field->value, 0, most);
            if (!value) {
                return fail(*field, std::string(key) + " " + quoted(field->value) +
                                        " invalide : entier de 0 à " + std::to_string(most) +
                                        " attendu");
            }
            *target = static_cast<std::uint8_t>(*value);
        }
        item.mask = mask == 1;
        return std::nullopt;
    }

    std::optional<DataError> readModel(ItemDef& item) const {
        const DataField* field = findField(_block, "model");
        if (field == nullptr) {
            return std::nullopt;
        }
        if (!isValidModelPath(field->value)) {
            return fail(*field, "chemin de modèle " + quoted(field->value) +
                                    " invalide (ex. « outils/hache_pierre », sans extension)");
        }
        item.model = std::string(field->value);
        return std::nullopt;
    }

    DataError fail(const DataField& field, std::string message) const {
        return makeError(_file, field.line, std::move(message));
    }

    const DataBlock& _block;
    std::string_view _file;
};

/// En-tête et clés du bloc ; erreur, ou nullopt si on peut le lire.
std::optional<DataError> checkItemBlock(const DataBlock& block, const ItemIndex& known,
                                        std::string_view file) {
    if (block.kind != "item") {
        return makeError(file, block.line,
                         "type de bloc " + quoted(block.kind) + " inattendu : « item » attendu");
    }
    if (!isValidKey(block.id)) {
        return makeError(file, block.line,
                         "identifiant " + quoted(block.id) +
                             " invalide (minuscules, chiffres et « _ », ex. « stone_axe »)");
    }
    if (known.contains(block.id)) {
        return makeError(file, block.line, "objet " + quoted(block.id) + " déjà défini");
    }
    return checkBlockKeys(block, {kAllowedKeys, {}, kRequiredKeys}, file);
}

/// Munition d'une arme, lue avant que tous les objets soient connus.
struct PendingAmmo {
    std::size_t weapon; ///< rang de l'arme dans la liste
    const DataField* field;
};

/// Chaque munition citée doit être un objet « ammo » du fichier.
std::optional<DataError> resolveAmmo(const std::vector<PendingAmmo>& pending, ItemsRead& read,
                                     std::string_view file) {
    for (const PendingAmmo& entry : pending) {
        const auto found = read.byKey.find(entry.field->value);
        if (found == read.byKey.end() ||
            read.items[found->second.value].category != ItemCategory::Ammo) {
            return makeError(file, entry.field->line,
                             "munition " + quoted(entry.field->value) +
                                 " inconnue ou qui n'est pas un objet « ammo »");
        }
        read.items[entry.weapon].attack->ammo = found->second;
    }
    return std::nullopt;
}

/// Un récipient (`leaves`, `fill`) devient un autre objet du fichier : une pile d'un seul.
std::optional<DataError> resolveContainers(const std::vector<DataBlock>& blocks, ItemsRead& read,
                                           std::string_view file) {
    for (std::size_t i = 0; i < blocks.size(); ++i) {
        ItemDef& item = read.items[i];
        for (const auto& [key, target] :
             {std::pair{"leaves", &item.leaves}, std::pair{"fill", &item.fill}}) {
            const DataField* field = findField(blocks[i], key);
            if (field == nullptr) {
                continue;
            }
            const auto found = read.byKey.find(field->value);
            if (found == read.byKey.end() || item.maxStack != 1) {
                return makeError(file, field->line,
                                 std::string(key) + " " + quoted(field->value) +
                                     " : objet inconnu, ou pile de plus d'un exemplaire");
            }
            *target = found->second;
        }
    }
    return std::nullopt;
}

} // namespace

ItemsRead readItems(const std::vector<DataBlock>& blocks, std::string_view file) {
    ItemsRead result;
    std::vector<PendingAmmo> pending;
    for (const DataBlock& block : blocks) {
        if (auto error = checkItemBlock(block, result.byKey, file)) {
            result.error = std::move(error);
            return result;
        }

        ItemDef item;
        item.id = ItemId{static_cast<std::uint16_t>(result.items.size())};
        item.key = std::string(block.id);
        const DataField* ammo = nullptr;
        if (auto error = ItemBlockReader(block, file).read(item, ammo)) {
            result.error = std::move(error);
            return result;
        }
        if (ammo != nullptr) {
            pending.push_back({result.items.size(), ammo});
        }
        result.byKey.emplace(item.key, item.id);
        result.items.push_back(std::move(item));
    }
    result.error = resolveAmmo(pending, result, file);
    if (!result.error) {
        result.error = resolveContainers(blocks, result, file);
    }
    return result;
}

} // namespace odyssee::data

#include "CreatureReader.hpp"

#include "DataValues.hpp"

#include <algorithm>
#include <array>
#include <span>
#include <string>
#include <utility>

namespace odyssee::data {

namespace {

constexpr std::array<std::string_view, 16> kAllowedKeys{
    "name",  "model", "temper", "health", "weak",   "resist", "group", "roam", "sight",
    "pace",  "body",  "attack", "flight", "carve",  "loot",   "skin"};
constexpr std::array<std::string_view, 4> kRepeatableKeys{"weak", "resist", "loot", "skin"};
constexpr std::array<std::string_view, 9> kRequiredKeys{"name", "model", "temper", "health", "group",
                                                        "roam", "sight", "pace",   "body"};

constexpr std::uint32_t kMaxHealth = 10000;
constexpr std::uint32_t kMaxGroup = 8;
constexpr std::uint32_t kMaxCarves = 20;
constexpr std::size_t kMaxLoot = 6;

/// Lit un bloc dont les clés sont déjà vérifiées. Erreur, ou nullopt si `creature` est rempli.
class CreatureBlockReader {
  public:
    CreatureBlockReader(const DataBlock& block, const Catalog& items, std::string_view file)
        : _block(block), _items(items), _file(file) {}

    std::optional<DataError> read(CreatureDef& creature) const {
        if (auto error = readLooks(creature)) {
            return error;
        }
        if (auto error = readLife(creature)) {
            return error;
        }
        if (auto error = readHabits(creature)) {
            return error;
        }
        if (auto error = readMoves(creature)) {
            return error;
        }
        if (auto error = readSpoils("loot", creature.loot)) {
            return error;
        }
        return readSpoils("skin", creature.skins);
    }

  private:
    std::optional<DataError> readLooks(CreatureDef& creature) const {
        const DataField& name = *findField(_block, "name");
        const DataField& model = *findField(_block, "model");
        if (name.value.size() > kMaxNameLength) {
            return fail(name, "nom trop long");
        }
        if (!isValidModelPath(model.value) || model.value.size() > kMaxModelPathLength) {
            return fail(model, "modèle " + quoted(model.value) + " invalide");
        }
        creature.name = std::string(name.value);
        creature.model = std::string(model.value);
        return std::nullopt;
    }

    std::optional<DataError> readLife(CreatureDef& creature) const {
        const DataField& temper = *findField(_block, "temper");
        const auto known = parseTemper(temper.value);
        if (!known) {
            return fail(temper, "caractère " + quoted(temper.value) +
                                    " inconnu (timid, fierce, hunter, bird)");
        }
        creature.temper = *known;
        const DataField& health = *findField(_block, "health");
        const auto points = parseNumber(health.value, 1, kMaxHealth);
        if (!points) {
            return fail(health, "PV " + quoted(health.value) + " invalides");
        }
        creature.health = static_cast<std::uint16_t>(*points);
        return readResistances(creature);
    }

    /// Lignes `weak = type %` et `resist = type %`.
    std::optional<DataError> readResistances(CreatureDef& creature) const {
        for (const DataField& field : _block.fields) {
            if (field.key != "weak" && field.key != "resist") {
                continue;
            }
            const auto words = splitWords(field.value);
            const auto type = words.size() == 2 ? parseDamageType(words[0]) : std::nullopt;
            const auto percent = words.size() == 2 ? parseNumber(words[1], 1, 100) : std::nullopt;
            if (!type || !percent) {
                return fail(field, "« type pourcentage » attendu (ex. « slash 25 »)");
            }
            const auto value = static_cast<std::int16_t>(*percent);
            creature.resistPercent[static_cast<std::size_t>(*type)] =
                field.key == "weak" ? static_cast<std::int16_t>(-value) : value;
        }
        return std::nullopt;
    }

    std::optional<DataError> readHabits(CreatureDef& creature) const {
        const DataField& group = *findField(_block, "group");
        const auto words = splitWords(group.value);
        const auto least = words.size() == 2 ? parseNumber(words[0], 1, kMaxGroup) : std::nullopt;
        const auto most = words.size() == 2 ? parseNumber(words[1], 1, kMaxGroup) : std::nullopt;
        if (!least || !most || *least > *most) {
            return fail(group, "« au moins, au plus » attendu, de 1 à 8 (ex. « 2 4 »)");
        }
        creature.groupLeast = static_cast<std::uint8_t>(*least);
        creature.groupMost = static_cast<std::uint8_t>(*most);
        if (const DataField* carve = findField(_block, "carve")) {
            const auto hits = parseNumber(carve->value, 1, kMaxCarves);
            if (!hits) {
                return fail(*carve, "coups de dépeçage " + quoted(carve->value) + " invalides");
            }
            creature.carves = static_cast<std::uint8_t>(*hits);
        }
        if (auto error = readDecimals("roam", std::span(&creature.roamCm, 1))) {
            return error;
        }
        return readDecimals("sight", std::span(&creature.sightCm, 1));
    }

    std::optional<DataError> readMoves(CreatureDef& creature) const {
        if (auto error = readDecimals("pace", creature.paceCm)) {
            return error;
        }
        std::array<std::uint16_t, 2> body{};
        if (auto error = readDecimals("body", body)) {
            return error;
        }
        creature.bodyRadiusCm = body[0];
        creature.bodyHeightCm = body[1];
        if (auto error = readAttack(creature)) {
            return error;
        }
        return readFlight(creature);
    }

    /// `attack = dégâts portée durée instant`, obligatoire pour ceux qui attaquent.
    std::optional<DataError> readAttack(CreatureDef& creature) const {
        const bool fights = creature.temper == Temper::Fierce || creature.temper == Temper::Hunter;
        if (findField(_block, "attack") == nullptr) {
            return fights ? std::optional(makeError(_file, _block.line, "« attack » manque"))
                          : std::nullopt;
        }
        std::array<std::uint16_t, 4> values{};
        if (auto error = readDecimals("attack", values)) {
            return error;
        }
        creature.attack = CreatureAttack{static_cast<std::uint16_t>(values[0] / 100), values[1],
                                         static_cast<std::uint16_t>(values[2] * 10),
                                         static_cast<std::uint16_t>(values[3] * 10)};
        return std::nullopt;
    }

    /// `flight = hauteur envol atterrissage`, obligatoire pour un oiseau.
    std::optional<DataError> readFlight(CreatureDef& creature) const {
        if (findField(_block, "flight") == nullptr) {
            return creature.temper == Temper::Bird
                       ? std::optional(makeError(_file, _block.line, "« flight » manque"))
                       : std::nullopt;
        }
        std::array<std::uint16_t, 3> values{};
        if (auto error = readDecimals("flight", values)) {
            return error;
        }
        creature.flight = CreatureFlight{values[0], static_cast<std::uint16_t>(values[1] * 10),
                                         static_cast<std::uint16_t>(values[2] * 10)};
        return std::nullopt;
    }

    /// Lignes `loot = objet quantité` (ou `skin`).
    std::optional<DataError> readSpoils(std::string_view key, std::vector<ItemStack>& out) const {
        for (const DataField& field : _block.fields) {
            if (field.key != key) {
                continue;
            }
            const auto words = splitWords(field.value);
            const auto item = words.size() == 2 ? _items.findItem(words[0]) : std::nullopt;
            const auto count =
                item ? parseNumber(words[1], 1, _items.item(*item)->maxStack) : std::nullopt;
            if (!count || out.size() >= kMaxLoot) {
                return fail(field, "« objet quantité » attendu, objet de items.txt (ex. « hide 2 »)");
            }
            out.push_back({*item, static_cast<std::uint16_t>(*count)});
        }
        return std::nullopt;
    }

    /// Autant de nombres décimaux que de cases dans `out`, rendus en centièmes.
    std::optional<DataError> readDecimals(std::string_view key,
                                          std::span<std::uint16_t> out) const {
        const DataField& field = *findField(_block, key);
        const auto words = splitWords(field.value);
        if (words.size() != out.size()) {
            return fail(field, std::to_string(out.size()) + " nombre(s) attendu(s)");
        }
        for (std::size_t i = 0; i < out.size(); ++i) {
            const auto value = parseHundredths(words[i], 1, 20000);
            if (!value) {
                return fail(field, "nombre " + quoted(words[i]) + " invalide (0.01 à 200)");
            }
            out[i] = static_cast<std::uint16_t>(*value);
        }
        return std::nullopt;
    }

    DataError fail(const DataField& field, std::string message) const {
        return makeError(_file, field.line, std::move(message));
    }

    const DataBlock& _block;
    const Catalog& _items;
    std::string_view _file;
};

/// En-tête et clés du bloc ; erreur, ou nullopt si on peut le lire.
std::optional<DataError> checkCreatureBlock(const DataBlock& block,
                                            const std::vector<CreatureDef>& known,
                                            std::string_view file) {
    if (block.kind != "creature" || !isValidKey(block.id)) {
        return makeError(file, block.line, "« [creature identifiant] » attendu");
    }
    if (std::ranges::find(known, block.id, &CreatureDef::key) != known.end()) {
        return makeError(file, block.line, "animal " + quoted(block.id) + " déjà défini");
    }
    if (known.size() >= kMaxCreatures) {
        return makeError(file, block.line, "trop d'animaux (maximum 16)");
    }
    return checkBlockKeys(block, {kAllowedKeys, kRepeatableKeys, kRequiredKeys}, file);
}

} // namespace

std::optional<Temper> parseTemper(std::string_view text) {
    constexpr std::array<std::string_view, 4> kNames{"timid", "fierce", "hunter", "bird"};
    const auto found = std::ranges::find(kNames, text);
    return found == kNames.end() ? std::nullopt
                                 : std::optional(static_cast<Temper>(found - kNames.begin()));
}

CreaturesRead readCreatures(const std::vector<DataBlock>& blocks, const Catalog& items,
                            std::string_view file) {
    CreaturesRead result;
    for (const DataBlock& block : blocks) {
        CreatureDef creature;
        creature.rank = static_cast<std::uint8_t>(result.creatures.size());
        creature.key = std::string(block.id);
        result.error = checkCreatureBlock(block, result.creatures, file);
        if (!result.error) {
            result.error = CreatureBlockReader(block, items, file).read(creature);
        }
        if (result.error) {
            return result;
        }
        result.creatures.push_back(std::move(creature));
    }
    return result;
}

} // namespace odyssee::data

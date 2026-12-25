#include "AttackReader.hpp"

#include "DataValues.hpp"

#include <algorithm>
#include <string>
#include <utility>

namespace odyssee::data {

namespace {

constexpr std::uint32_t kMaxDamage = 1000;
constexpr std::uint32_t kMaxPellets = 16;
constexpr std::uint32_t kMaxMagazine = 50;

class AttackBlockReader {
  public:
    AttackBlockReader(const DataBlock& block, std::string_view file) : _block(block), _file(file) {}

    std::optional<DataError> read(ItemDef& item, const DataField*& ammo) const {
        const auto first = std::find_if(_block.fields.begin(), _block.fields.end(), isAttackKey);
        if (first == _block.fields.end()) {
            return std::nullopt; // pas de coup : l'objet frappe comme le poing
        }
        if (item.category != ItemCategory::Tool && item.category != ItemCategory::Weapon) {
            return fail(first->line, "un coup (" + std::string(first->key) +
                                         ") est réservé aux objets « tool » et « weapon »");
        }
        for (std::string_view key : {"damage", "damage_type", "reach", "cooldown"}) {
            if (findField(_block, key) == nullptr) {
                return fail(_block.line, "un coup demande damage, damage_type, reach et cooldown");
            }
        }
        AttackDef attack;
        if (auto error = readStrength(attack)) {
            return error;
        }
        if (auto error = readTiming(attack)) {
            return error;
        }
        if (auto error = readMagazine(attack)) {
            return error;
        }
        item.attack = attack;
        ammo = findField(_block, "ammo");
        return std::nullopt;
    }

  private:
    static bool isAttackKey(const DataField& field) {
        return std::find(kAttackKeys.begin(), kAttackKeys.end(), field.key) != kAttackKeys.end();
    }

    /// Dégâts par coup, type et nombre de plombs.
    std::optional<DataError> readStrength(AttackDef& attack) const {
        const DataField& damage = *findField(_block, "damage");
        const auto points = parseNumber(damage.value, 1, kMaxDamage);
        if (!points) {
            return fail(damage.line, "dégâts " + quoted(damage.value) + " invalides : entier de 1 à " +
                                         std::to_string(kMaxDamage) + " attendu");
        }
        const DataField& typeField = *findField(_block, "damage_type");
        const auto type = parseDamageType(typeField.value);
        if (!type) {
            return fail(typeField.line, "type de dégâts " + quoted(typeField.value) +
                                            " inconnu (blunt, slash, pierce, bullet)");
        }
        attack.damage = static_cast<std::uint16_t>(*points);
        attack.type = *type;
        return readPellets(attack);
    }

    std::optional<DataError> readPellets(AttackDef& attack) const {
        const DataField* field = findField(_block, "pellets");
        if (field == nullptr) {
            return std::nullopt;
        }
        const auto pellets = parseNumber(field->value, 1, kMaxPellets);
        if (!pellets) {
            return fail(field->line, "plombs " + quoted(field->value) + " invalides : entier de 1 à " +
                                         std::to_string(kMaxPellets) + " attendu");
        }
        attack.pellets = static_cast<std::uint8_t>(*pellets);
        return std::nullopt;
    }

    /// Portée (m, 0.1 à 100) et délai entre deux coups (s, 0.05 à 10), en centièmes.
    std::optional<DataError> readTiming(AttackDef& attack) const {
        const DataField& reach = *findField(_block, "reach");
        const auto reachCm = parseHundredths(reach.value, 10, 10'000);
        if (!reachCm) {
            return fail(reach.line, "portée " + quoted(reach.value) +
                                        " invalide : mètres de 0.1 à 100 attendus (ex. 2.5)");
        }
        const DataField& cooldown = *findField(_block, "cooldown");
        const auto hundredths = parseHundredths(cooldown.value, 5, 1'000);
        if (!hundredths) {
            return fail(cooldown.line, "délai " + quoted(cooldown.value) +
                                           " invalide : secondes de 0.05 à 10 attendues (ex. 0.8)");
        }
        attack.reachCm = static_cast<std::uint16_t>(*reachCm);
        attack.cooldownMs = static_cast<std::uint16_t>(*hundredths * 10);
        return std::nullopt;
    }

    /// Chargeur (tirs) et durée du rechargement (s, 0.05 à 10) : les deux ou aucun, avec une munition.
    std::optional<DataError> readMagazine(AttackDef& attack) const {
        const DataField* magazine = findField(_block, "magazine");
        const DataField* reload = findField(_block, "reload");
        if (magazine == nullptr && reload == nullptr) {
            return std::nullopt;
        }
        if (magazine == nullptr || reload == nullptr || findField(_block, "ammo") == nullptr) {
            return fail((magazine ? magazine : reload)->line,
                        "un chargeur demande magazine, reload et ammo");
        }
        const auto rounds = parseNumber(magazine->value, 1, kMaxMagazine);
        if (!rounds) {
            return fail(magazine->line, "chargeur " + quoted(magazine->value) +
                                            " invalide : entier de 1 à " +
                                            std::to_string(kMaxMagazine) + " attendu");
        }
        const auto hundredths = parseHundredths(reload->value, 5, 1'000);
        if (!hundredths) {
            return fail(reload->line, "rechargement " + quoted(reload->value) +
                                          " invalide : secondes de 0.05 à 10 attendues (ex. 2.4)");
        }
        attack.magazine = static_cast<std::uint8_t>(*rounds);
        attack.reloadMs = static_cast<std::uint16_t>(*hundredths * 10);
        return std::nullopt;
    }

    [[nodiscard]] DataError fail(std::size_t line, std::string message) const {
        return makeError(_file, line, std::move(message));
    }

    const DataBlock& _block;
    std::string_view _file;
};

} // namespace

std::optional<DataError> readAttack(const DataBlock& block, std::string_view file, ItemDef& item,
                                    const DataField*& ammo) {
    return AttackBlockReader(block, file).read(item, ammo);
}

} // namespace odyssee::data

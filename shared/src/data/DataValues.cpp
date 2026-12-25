#include "DataValues.hpp"

#include <algorithm>
#include <charconv>
#include <utility>

namespace odyssee::data {

namespace {

bool contains(std::span<const std::string_view> list, std::string_view key) {
    return std::find(list.begin(), list.end(), key) != list.end();
}

bool isKeyStart(char c) {
    return c >= 'a' && c <= 'z';
}

bool isKeyChar(char c) {
    return isKeyStart(c) || (c >= '0' && c <= '9') || c == '_';
}

} // namespace

std::string quoted(std::string_view text) {
    return "« " + std::string(text) + " »";
}

DataError makeError(std::string_view file, std::size_t line, std::string message) {
    return DataError{std::string(file), line, std::move(message)};
}

std::optional<std::uint32_t> parseNumber(std::string_view text, std::uint32_t min,
                                         std::uint32_t max) {
    std::uint32_t value = 0;
    const char* end = text.data() + text.size();
    const auto [stop, error] = std::from_chars(text.data(), end, value);
    if (error != std::errc{} || stop != end || value < min || value > max) {
        return std::nullopt;
    }
    return value;
}

std::optional<std::uint32_t> parseHundredths(std::string_view text, std::uint32_t min,
                                             std::uint32_t max) {
    const std::size_t dot = text.find('.');
    const std::string_view whole = text.substr(0, dot);
    const std::string_view fraction =
        dot == std::string_view::npos ? std::string_view{} : text.substr(dot + 1);
    const bool fractionOk =
        dot == std::string_view::npos ||
        (!fraction.empty() && fraction.size() <= 2 &&
         std::all_of(fraction.begin(), fraction.end(), [](char c) { return c >= '0' && c <= '9'; }));
    const auto units = whole.empty() ? std::nullopt : parseNumber(whole, 0, max / 100);
    if (!units || !fractionOk) {
        return std::nullopt;
    }
    std::uint32_t cents = 0;
    for (std::size_t i = 0; i < 2; ++i) {
        const char digit = i < fraction.size() ? fraction[i] : '0';
        cents = cents * 10 + static_cast<std::uint32_t>(digit - '0');
    }
    const std::uint32_t value = *units * 100 + cents;
    if (value < min || value > max) {
        return std::nullopt;
    }
    return value;
}

std::vector<std::string_view> splitWords(std::string_view text) {
    constexpr std::string_view kBlanks = " \t";
    std::vector<std::string_view> words;
    std::size_t start = text.find_first_not_of(kBlanks);
    while (start != std::string_view::npos) {
        const std::size_t end = text.find_first_of(kBlanks, start);
        words.push_back(text.substr(start, end - start));
        start = text.find_first_not_of(kBlanks, end);
    }
    return words;
}

bool isValidKey(std::string_view text) {
    if (text.empty() || text.size() > kMaxKeyLength || !isKeyStart(text.front())) {
        return false;
    }
    return std::all_of(text.begin(), text.end(), isKeyChar);
}

bool isValidModelPath(std::string_view text) {
    if (text.empty() || text.size() > kMaxModelPathLength) {
        return false;
    }
    while (true) {
        const std::size_t slash = text.find('/');
        if (!isValidKey(text.substr(0, slash))) {
            return false;
        }
        if (slash == std::string_view::npos) {
            return true;
        }
        text.remove_prefix(slash + 1);
    }
}

std::optional<DataError> checkBlockKeys(const DataBlock& block, const BlockKeys& keys,
                                        std::string_view file) {
    for (const DataField& field : block.fields) {
        if (!contains(keys.allowed, field.key)) {
            return makeError(file, field.line, "clé inconnue " + quoted(field.key));
        }
        if (!contains(keys.repeatable, field.key) && findField(block, field.key) != &field) {
            return makeError(file, field.line, "clé " + quoted(field.key) + " répétée");
        }
    }
    for (const std::string_view key : keys.required) {
        if (findField(block, key) == nullptr) {
            return makeError(file, block.line, "clé " + quoted(key) + " manquante dans ce bloc");
        }
    }
    return std::nullopt;
}

const DataField* findField(const DataBlock& block, std::string_view key) {
    for (const DataField& field : block.fields) {
        if (field.key == key) {
            return &field;
        }
    }
    return nullptr;
}

} // namespace odyssee::data

#include "boss/sheets/Sheets.hpp"

#include <algorithm>

namespace odyssee::server {

namespace {

constexpr std::array<const BrawlerSheet*, 4> kSheets{&sheets::kMere, &sheets::kDecontamineur,
                                                     &sheets::kFourgon, &sheets::kForeur};

} // namespace

std::span<const BrawlerSheet* const> brawlerSheets() {
    return kSheets;
}

const BrawlerSheet* brawlerSheetOf(std::string_view marker) {
    const auto found = std::ranges::find(kSheets, marker, &BrawlerSheet::marker);
    return found == kSheets.end() ? nullptr : *found;
}

} // namespace odyssee::server

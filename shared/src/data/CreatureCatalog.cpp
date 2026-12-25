#include "odyssee/data/CreatureCatalog.hpp"

#include "CreatureReader.hpp"
#include "TextFile.hpp"
#include "odyssee/data/DataText.hpp"

#include <algorithm>
#include <utility>

namespace odyssee::data {

CreatureCatalogResult CreatureCatalog::fromText(std::string_view text, const Catalog& items) {
    return build(text, "creatures.txt", items);
}

CreatureCatalogResult CreatureCatalog::fromDirectory(const std::string& dataDir,
                                                     const Catalog& items) {
    const std::string path = dataDir + "/creatures.txt";
    const auto text = readTextFile(path);
    if (!text) {
        return {std::nullopt, DataError{path, 0, "impossible de lire le fichier"}};
    }
    return build(*text, path, items);
}

CreatureCatalogResult CreatureCatalog::build(std::string_view text, std::string_view file,
                                             const Catalog& items) {
    const DataBlocks blocks = parseDataText(text, file);
    if (blocks.error) {
        return {std::nullopt, blocks.error};
    }
    CreaturesRead read = readCreatures(blocks.blocks, items, file);
    if (read.error) {
        return {std::nullopt, std::move(read.error)};
    }

    CreatureCatalog catalog;
    catalog._creatures = std::move(read.creatures);
    return {std::move(catalog), std::nullopt};
}

const CreatureDef* CreatureCatalog::find(std::string_view key) const {
    const auto found = std::ranges::find(_creatures, key, &CreatureDef::key);
    return found == _creatures.end() ? nullptr : &*found;
}

} // namespace odyssee::data

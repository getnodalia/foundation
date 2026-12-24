#!/usr/bin/env bash
# SPDX-License-Identifier: MIT OR Apache-2.0
# Regenerate src/data from the public CLDR and ICU releases.
# Needs: curl, unzip, python3 and cargo. Run from anywhere; works in a new temporary directory.
set -euo pipefail

CLDR=48.2.1
ICUEXPORT=78.1rc
DATAGEN=2.3.0
COLLATION_LOCALES="en ar bg cs da de el es et fa fi fr hi hr hu id it ja ka kk ko lt nl pl pt-BR ru sl sr sr-Latn sv te tr uk vi zh-Hans zh-Hant"

here=$(cd "$(dirname "$0")" && pwd)
data=$here/../src/data
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
mkdir "$work/cldr" "$work/icu" "$work/tools"

curl --proto "=https" -sSfL -o "$work/cldr.zip" "https://github.com/unicode-org/cldr-json/releases/download/$CLDR/cldr-$CLDR-json-full.zip"
curl --proto "=https" -sSfL -o "$work/icu.zip" "https://github.com/unicode-org/icu/releases/download/release-$ICUEXPORT/icu4x-icuexportdata-$ICUEXPORT.zip"
unzip -q "$work/cldr.zip" -d "$work/cldr"
unzip -q "$work/icu.zip" -d "$work/icu"
cargo install icu4x-datagen --version "$DATAGEN" --root "$work/tools" --no-default-features \
    --features provider,blob_exporter,rayon,networking,use_wasm

datagen() {
    "$work/tools/bin/icu4x-datagen" --format blob --cldr-root "$work/cldr" --icuexport-root "$work/icu" \
        --deduplication maximal --overwrite "$@"
}
datagen --markers DecimalSymbolsV1 DecimalDigitsV1 PluralsCardinalV1 --locales full -o "$data/core.postcard"
# shellcheck disable=SC2086
datagen --markers CollationRootV1 CollationTailoringV1 CollationDiacriticsV1 CollationJamoV1 CollationReorderingV1 \
    CollationMetadataV1 CollationSpecialPrimariesV1 --locales $COLLATION_LOCALES \
    --attribute-filter 'collator=/^(pinyin|stroke)?$/' -o "$data/collation.postcard"

python3 -I "$here/tables.py" "$work/cldr"
cp "$work/cldr/LICENSE" "$here/../LICENSE-UNICODE"

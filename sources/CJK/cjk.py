# SPDX-License-Identifier: OFL-1.1
"""Original Arco kana and Han study. Centre lines in a 100 × 100 drawing square."""

import math, unicodedata, subprocess, json
from pathlib import Path
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.basePen import BasePen
from fontTools.svgLib.path import parse_path
import formats
from portable import shape
from extra import extra
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.ttLib import TTFont

# Coordinates run down the page. Each M starts a separate flat-cut stroke.
KATA = {
    "ア": "M10 19 H88 Q83 42 61 53 M48 36 Q49 73 22 87",
    "イ": "M80 11 Q54 43 9 57 M55 36 V90",
    "ウ": "M50 8 V25 M15 50 V26 H85 Q83 77 30 88",
    "エ": "M16 23 H84 M50 23 V77 M8 77 H92",
    "オ": "M9 32 H91 M66 9 V81 Q66 91 45 85 M59 32 Q40 64 9 75",
    "カ": "M11 31 H85 Q83 78 78 84 Q75 89 56 85 M48 9 Q45 69 11 86",
    "キ": "M14 30 L83 23 M9 60 L90 51 M42 8 L59 92",
    "ク": "M42 10 Q33 36 11 49 M36 24 H85 Q76 75 22 88",
    "ケ": "M35 10 Q29 34 9 53 M28 30 H93 M65 30 Q64 74 28 88",
    "コ": "M15 22 H83 V84 M14 78 H82",
    "サ": "M7 34 H93 M31 12 V59 M71 10 V42 Q71 78 35 89",
    "シ": "M22 14 L46 27 M11 39 L36 52 M15 85 Q65 78 88 26",
    "ス": "M17 20 H78 Q65 63 9 86 M55 55 L90 86",
    "セ": "M8 40 L90 27 Q84 46 65 58 M34 10 V71 Q34 88 87 81",
    "ソ": "M15 19 L32 48 M83 15 Q77 68 26 88",
    "タ": "M42 10 Q31 38 10 51 M35 24 H86 Q75 74 20 89 M34 43 L63 63",
    "チ": "M19 23 Q54 21 79 11 M9 48 H91 M55 18 Q59 77 24 88",
    "ツ": "M12 25 L23 49 M39 16 L49 43 M86 19 Q79 77 28 89",
    "テ": "M18 18 H82 M9 44 H91 M56 44 Q55 80 22 89",
    "ト": "M34 9 V91 M34 37 Q63 47 83 61",
    "ナ": "M9 36 H91 M57 9 Q61 74 20 88",
    "ニ": "M19 23 H81 M9 77 H91",
    "ヌ": "M17 20 H80 Q67 68 10 87 M28 40 Q62 59 86 82",
    "ネ": "M41 8 L61 17 M15 32 H79 Q53 63 8 73 M50 55 V92 M60 56 L91 75",
    "ノ": "M77 12 Q67 67 18 87",
    "ハ": "M34 23 Q28 60 8 81 M61 20 Q81 52 91 81",
    "ヒ": "M22 11 V70 Q22 84 41 84 H86 M23 48 Q57 42 83 28",
    "フ": "M12 21 H86 Q78 73 24 87",
    "ヘ": "M7 55 L33 26 Q37 22 42 27 L93 76",
    "ホ": "M12 32 H88 M50 9 V81 Q50 91 33 85 M28 48 L9 77 M72 48 L91 77",
    "マ": "M8 23 H90 Q74 51 49 65 M25 43 L66 86",
    "ミ": "M24 13 L80 25 M22 42 L73 54 M16 71 L83 88",
    "ム": "M46 10 L15 80 M8 81 L84 72 M65 49 L91 87",
    "メ": "M77 11 Q58 65 9 88 M24 31 Q64 55 84 76",
    "モ": "M17 20 H83 M8 48 H92 M42 20 V72 Q42 85 57 85 H83",
    "ヤ": "M7 39 L90 24 Q85 45 66 58 M30 11 L47 90",
    "ユ": "M19 27 H73 L67 76 M8 76 H92",
    "ヨ": "M16 19 H82 V86 M19 49 H82 M15 80 H82",
    "ラ": "M19 17 H81 M11 40 H87 Q79 81 27 89",
    "リ": "M28 13 V58 M73 10 V41 Q73 79 32 89",
    "ル": "M32 17 V40 Q32 71 9 86 M57 12 V84 Q79 76 92 47",
    "レ": "M25 12 V85 Q65 76 89 39",
    "ロ": "M17 86 V20 H83 V86 M17 78 H83",
    "ワ": "M16 51 V21 H84 Q84 75 32 88",
    "ヲ": "M15 19 H85 Q80 72 26 88 M16 46 H78",
    "ン": "M15 17 L42 35 M14 85 Q66 76 89 25",
    "ヰ": "M16 28 H87 M28 28 V62 M8 62 H92 M61 10 V91",
    "ヱ": "M15 21 H85 Q79 37 63 47 M47 36 V78 M8 78 H92",
    "ー": "M8 50 H92",
    "・": "M44 50 H56",
    "、": "M14 68 L34 87",
    "。": "M25 65 C42 65 42 90 25 90 C8 90 8 65 25 65",
    "「": "M69 7 H35 V70",
    "」": "M31 93 H65 V30",
    "（": "M64 5 Q23 50 64 95",
    "）": "M36 5 Q77 50 36 95",
    "，": "M21 68 Q21 80 11 88",
    "．": "M15 82 H24",
    "！": "M50 9 V64 M50 79 V89",
    "？": "M22 32 C23 3 78 2 78 30 Q78 43 59 51 Q50 56 50 66 M50 79 V89",
}
HIRA = {
    "ゐ": "M21 18 L57 13 C54 48 26 107 13 71 C1 37 78 15 86 53 C95 96 37 94 52 73 Q62 60 79 82",
    "ゑ": "M25 14 L68 10 L28 40 C97 8 96 70 48 57 Q33 51 46 44 Q57 40 65 54 M24 70 L9 89 M40 67 Q61 85 38 88 L29 86 M71 70 L91 87",
    "あ": "M13 29 Q47 29 76 23 M42 9 Q29 57 45 87 M68 34 C61 61 17 102 13 74 C9 47 84 25 87 63 Q89 84 59 90",
    "い": "M15 20 C10 64 29 105 40 56 M66 23 Q85 39 88 72",
    "う": "M32 10 L68 17 M16 42 Q83 18 78 54 Q75 82 35 90",
    "え": "M32 10 L68 17 M16 37 L73 31 L10 88 M39 62 Q57 52 59 72 Q59 88 89 84",
    "お": "M11 31 L59 26 M36 9 V76 Q36 95 14 76 C0 62 77 27 86 60 Q92 85 57 86 M67 15 L88 31",
    "か": "M8 37 Q53 27 59 36 Q67 47 54 81 Q51 89 34 82 M40 9 Q32 56 10 85 M71 23 Q85 36 92 58",
    "き": "M16 28 Q58 26 78 18 M11 48 Q58 46 86 35 M40 7 Q51 41 73 62 L54 59 M26 60 Q4 91 72 86",
    "く": "M71 10 L28 46 Q23 50 29 55 L74 90",
    "け": "M19 13 Q9 51 19 83 L28 64 M36 36 L91 32 M67 9 Q77 75 48 89",
    "こ": "M21 23 Q52 18 79 22 M22 55 Q0 90 85 79",
    "さ": "M12 34 Q50 34 85 23 M43 8 Q54 39 76 59 L56 56 M28 52 Q-2 89 74 85",
    "し": "M29 10 L27 67 C27 102 72 86 87 54",
    "す": "M6 30 L94 26 M59 8 V55 C58 73 31 68 37 51 C44 33 81 52 38 90",
    "せ": "M7 41 L93 32 M69 10 V55 Q69 64 52 60 M29 16 V69 Q29 90 83 82",
    "そ": "M22 16 L71 12 L25 46 M9 48 L90 39 C43 43 22 85 73 87",
    "た": "M9 31 Q40 30 58 24 M39 8 Q32 56 12 88 M49 42 Q66 37 87 39 M47 63 Q36 87 89 83",
    "ち": "M12 30 Q51 30 81 24 M43 8 L28 57 Q77 32 85 61 Q91 90 31 87",
    "つ": "M8 38 C40 26 83 12 89 45 Q95 76 30 82",
    "て": "M8 27 L90 18 C52 19 6 79 76 86",
    "と": "M29 10 L43 46 M82 27 C16 46 -11 97 85 82",
    "な": "M9 29 L55 24 M39 8 Q30 47 10 71 M65 20 L89 33 M65 41 L67 72 C68 96 24 89 38 70 Q52 54 90 79",
    "に": "M22 12 Q12 48 19 85 L29 64 M43 28 L83 25 M44 56 Q27 85 88 79",
    "ぬ": "M19 19 Q31 63 49 79 M59 9 C55 43 21 104 13 67 C7 33 73 9 83 49 C94 93 47 94 55 74 Q62 62 91 84",
    "ね": "M10 33 L40 27 L8 76 M33 8 L31 92 M33 47 C64 10 89 16 81 65 C76 96 45 86 50 74 Q57 60 92 82",
    "の": "M53 19 C45 65 21 103 13 59 C8 21 76 0 87 44 Q95 81 56 87",
    "は": "M20 11 Q10 57 19 85 L28 64 M35 34 L90 30 M67 9 L70 72 C69 95 29 88 39 71 Q49 57 91 80",
    "ひ": "M9 28 L37 21 C-23 96 89 122 73 34 M66 12 Q75 36 93 47",
    "ふ": "M37 9 L64 21 L47 33 M43 41 C83 72 62 100 30 81 M23 57 L7 79 M73 50 Q85 61 92 76",
    "へ": "M7 56 Q22 44 31 30 Q37 23 43 30 Q68 57 93 72",
    "ほ": "M18 12 Q8 54 17 85 L27 65 M36 18 L86 15 M34 40 L90 36 M65 17 L68 73 C68 95 26 88 39 70 Q52 57 91 81",
    "ま": "M14 26 L85 22 M17 45 L80 41 M55 8 L57 73 C57 96 10 88 23 70 Q36 56 87 80",
    "み": "M20 18 L56 15 C43 58 27 94 13 74 C-1 48 56 38 93 67 M78 30 Q74 75 47 89",
    "む": "M9 30 L59 25 M39 8 L36 56 C35 79 7 70 15 52 C26 34 48 59 36 71 Q27 93 73 84 Q88 81 78 56 M69 16 L89 32",
    "め": "M20 18 Q28 58 50 78 M62 8 C55 48 21 107 12 67 C2 23 79 11 87 49 Q94 80 58 87",
    "も": "M14 25 L74 29 M10 50 Q34 56 71 54 M48 8 C42 43 17 90 57 88 Q99 87 80 49",
    "や": "M7 44 C37 35 83 10 89 38 Q94 60 59 59 M22 15 L48 90 M46 8 L58 22",
    "ゆ": "M16 21 Q10 49 18 73 C25 25 83 7 88 43 C92 73 55 81 36 59 M53 9 Q71 67 38 90",
    "よ": "M51 9 L55 73 C54 98 4 87 18 68 Q32 52 89 80 M52 34 L85 29",
    "ら": "M30 10 L67 19 M25 30 L19 61 C43 39 80 36 85 58 Q92 90 30 87",
    "り": "M29 12 Q19 35 25 59 C38 5 72 0 74 39 Q79 76 38 90",
    "る": "M21 17 L72 13 L12 62 C57 29 93 44 84 67 C75 96 18 90 34 71 Q44 59 61 86",
    "れ": "M10 33 L39 26 L8 76 M32 8 L30 92 M32 49 Q84 -3 77 41 L73 72 Q72 90 94 72",
    "ろ": "M22 17 L72 13 L11 62 C41 39 81 37 86 58 Q92 89 33 86",
    "わ": "M10 33 L40 27 L8 76 M33 8 L31 92 M32 49 C64 9 92 28 87 56 Q85 80 56 84",
    "を": "M14 26 L77 21 M45 8 Q33 41 12 58 Q54 17 55 71 M89 37 C23 58 -3 95 84 85",
    "ん": "M48 9 L10 88 M23 64 Q54 26 55 68 Q58 107 92 58",
}
# Zhuyin. The short horizontal I is distinct from the prolongation bar and 一.
ZHUYIN = {
    "ㄅ": "M35 10 L21 36 H82 Q80 68 67 88 L48 81",
    "ㄆ": "M36 9 L17 35 H82 Q67 73 14 90 M23 46 Q64 65 84 89",
    "ㄇ": "M16 86 V18 H84 V86",
    "ㄈ": "M10 19 H88 M24 19 V82 H86",
    "ㄉ": "M13 30 H85 Q83 69 73 88 L54 81 M50 9 Q45 65 10 84",
    "ㄊ": "M9 33 H91 M52 9 Q48 53 18 82 L80 76 M62 54 L87 89",
    "ㄋ": "M15 16 H77 L44 46 H84 Q80 70 66 88 L46 80",
    "ㄌ": "M30 11 L15 41 H85 Q81 73 69 89 L49 82 M54 7 Q51 66 14 89",
    "ㄍ": "M39 10 L19 49 L41 89 M76 10 L56 49 L79 89",
    "ㄎ": "M9 17 H91 M46 17 L27 47 H78 Q74 72 62 89 L42 81",
    "ㄏ": "M12 18 H90 M35 18 V47 Q35 74 14 88",
    "ㄐ": "M27 14 V66 L65 53 M65 9 V91",
    "ㄑ": "M67 10 L33 49 Q55 69 70 90",
    "ㄒ": "M11 18 H89 M50 18 V90",
    "ㄓ": "M21 19 V60 H79 V19 M50 9 V84 M9 84 H91",
    "ㄔ": "M66 9 Q46 27 21 34 M81 27 Q51 53 11 63 M52 44 V91",
    "ㄕ": "M15 15 H84 V41 H31 M31 35 V51 Q31 78 13 90",
    "ㄖ": "M20 88 V16 H80 V88 M20 81 H80 M36 32 L62 61",
    "ㄗ": "M12 18 H84 V63 L64 56 M40 18 V91",
    "ㄘ": "M9 29 H91 M51 8 L36 53 H77 Q69 73 51 90",
    "ㄙ": "M51 12 Q41 51 15 79 L78 73 M60 49 L87 86",
    "ㄚ": "M14 12 L50 44 L86 12 M50 44 V91",
    "ㄛ": "M10 18 H90 M51 18 V47 H39 C3 47 15 88 47 86 Q71 87 84 68",
    "ㄜ": "M9 30 H91 M51 8 V52 H36 C7 52 15 88 48 87 Q71 87 84 68",
    "ㄝ": "M8 36 H92 M31 10 V85 H81 M73 10 L67 69",
    "ㄞ": "M8 16 H92 M30 16 L20 48 H84 Q80 72 69 89 M59 16 Q55 66 15 90",
    "ㄟ": "M16 20 L39 17 Q40 64 79 87",
    "ㄠ": "M50 9 L27 44 L57 47 M77 23 Q50 62 18 83 L78 77 M63 55 L87 90",
    "ㄡ": "M15 16 H81 Q64 59 12 88 M19 34 Q58 56 87 88",
    "ㄢ": "M10 17 H80 L66 49 M28 28 L21 49 H86 Q79 77 63 91",
    "ㄣ": "M26 10 L23 50 H82 Q75 76 63 90",
    "ㄤ": "M9 31 H91 M45 9 Q43 64 11 86 M57 31 V77 Q57 85 66 85 H89",
    "ㄥ": "M53 11 Q39 54 15 82 H86",
    "ㄦ": "M36 10 V42 Q36 75 12 89 M63 10 V75 Q63 86 73 86 H83 Q90 86 92 70",
    "ㄧ": "M16 50 H84",
    "ㄨ": "M13 15 Q64 50 86 89 M75 10 Q57 57 12 85",
    "ㄩ": "M20 16 V82 H81 M81 10 V89",
    "ㄪ": "M8 17 H92 M44 17 Q42 62 10 89 M40 43 H81 Q80 72 71 87 L50 82",
    "ㄫ": "M9 17 H91 M35 17 Q37 67 11 88 M63 17 V77 Q63 85 72 85 H89",
    "ㄬ": "M44 8 L58 21 M8 90 Q25 75 25 48 V27 H91",
    "ㄭ": "M10 19 H90 M50 19 V89 M19 81 V44 H81 V81",
    "ㄮ": "M47 8 L53 16 M12 30 H88 M50 30 V53 H35 C9 53 17 87 47 87 Q72 87 83 69",
    "ㄯ": "M15 15 H77 L40 45 H81 Q79 71 70 85 L53 78 M40 45 V89",
}
TONES = {
    "ˉ": "M9 21 H41",
    "ˊ": "M12 33 L37 8",
    "ˇ": "M8 14 L25 31 L42 14",
    "ˋ": "M12 8 L37 33",
    "˙": "M21 20 H30",
}
SIGNS = {
    "ゝ": "M28 19 Q56 40 71 65 Q76 76 45 80",
    "ヽ": "M28 23 Q55 44 73 78",
    "゛": "M34 14 L49 35 M55 8 L70 29",
    "゜": "M50 9 C68 9 68 36 50 36 C32 36 32 9 50 9",
    "ゟ": "M33 8 L17 87 M28 36 Q49 18 83 21 M24 61 C58 19 96 53 79 78 Q58 98 32 78",
    "ヿ": "M18 14 H65 V90",
    "゠": "M18 40 H82 M18 61 H82",
    "々": "M42 8 Q33 34 8 55 M36 23 H85 L54 69 M34 54 L73 88",
    "〇": "M50 9 C104 9 104 91 50 91 C-4 91 -4 9 50 9",
    "〆": "M86 10 L16 89 C6 15 52 17 76 64",
    "〻": "M34 9 C83 31 70 34 42 46 C12 59 116 80 28 90",
    "『": "M77 9 H28 V71 H43 V24 H77 V9",
    "』": "M23 91 H72 V29 H57 V76 H23 V91",
    "【": "M77 9 H35 V91 H77 Q39 50 77 9",
    "】": "M23 9 H65 V91 H23 Q61 50 23 9",
    "〈": "M69 7 L36 50 L69 93",
    "〉": "M31 7 L64 50 L31 93",
    "《": "M55 8 L24 50 L55 92 M78 8 L47 50 L78 92",
    "》": "M45 8 L76 50 L45 92 M22 8 L53 50 L22 92",
    "：": "M50 26 V36 M50 66 V76",
    "；": "M50 26 V36 M51 65 Q51 76 42 86",
    "〜": "M7 56 Q24 32 50 50 Q76 68 93 44",
}
PHONETIC = dict(
    zip(
        "ㇰㇱㇲㇳㇴㇵㇶㇷㇸㇹㇺㇻㇼㇽㇾㇿ",
        "クシストヌハヒフヘホムラリルレロ",
        strict=True,
    )
)

EXTENDED = {
    "ㆠ": "M31 8 L14 35 H86 Q79 65 63 84 C40 105 13 61 48 59 Q61 58 76 67",
    "ㆡ": "M9 15 H82 V55 L62 49 M45 16 V76 C45 104 3 82 22 66 Q30 59 45 63",
    "ㆢ": "M23 13 V54 L66 42 M66 8 V77 C66 100 25 86 41 68 Q48 61 66 62",
    "ㆣ": "M37 9 L16 49 L38 88 M73 10 L54 49 L74 86 C97 96 96 40 62 64",
    "ㆤ": "M8 40 L90 28 L73 51 M31 9 L34 72 Q35 91 83 80",
    "ㆥ": "M8 36 L90 24 L73 44 M31 8 L34 65 Q35 87 73 78 C104 66 69 44 61 62 Q55 75 84 89",
    "ㆦ": "M8 20 H92 M54 20 L19 57 L46 87 Q69 78 92 50",
    "ㆧ": "M9 18 H91 M50 18 L18 53 L46 85 C125 46 62 25 62 55 Q60 72 86 81",
    "ㆨ": "M13 18 Q59 48 82 85 M77 10 Q51 62 10 84 M53 48 H93",
    "ㆩ": "M12 12 L50 45 L86 10 M50 45 V77 C49 104 2 75 39 61 Q48 57 75 61",
    "ㆪ": "M8 51 H78 C103 49 69 9 59 38 Q55 48 56 68",
    "ㆫ": "M13 17 Q59 51 74 75 C95 92 97 38 68 56 Q56 61 56 86 M77 10 Q49 65 10 84",
    "ㆬ": "M15 87 V18 H85 V87 M50 18 V87",
    "ㆭ": "M7 16 H93 M31 16 Q32 70 9 87 M50 16 V86 M71 16 V76 Q71 86 93 86",
    "ㆮ": "M8 12 H92 M29 24 L19 46 H87 Q81 76 66 88 M60 12 Q51 59 28 81 C4 104 1 43 47 79",
    "ㆯ": "M48 8 L24 39 L60 36 M75 22 L15 80 Q98 74 87 55 C80 43 60 59 66 77 Q70 88 90 89",
    "ㆰ": "M14 9 L50 42 L86 9 M15 89 V43 H85 V89 M50 42 V91",
    "ㆱ": "M6 13 H94 M13 91 V35 H87 V91 M55 13 L29 56 L49 82 L73 57",
    "ㆲ": "M10 19 H90 M50 19 V81 M7 81 H93",
    "ㆳ": "M54 9 V76 C54 102 11 80 32 64 Q43 54 74 55",
    "ㆸ": "M8 27 H89 L12 75 H92",
    "ㆹ": "M13 27 V60 H92",
    "ㆺ": "M6 47 H94 M50 18 V77",
    "ㆼ": "M44 7 L24 39 Q66 52 89 84 M75 16 Q65 54 7 87",
    "ㆽ": "M8 16 H92 M42 16 L22 41 Q63 54 88 89 M79 29 Q62 67 9 90",
    "ㆾ": "M7 41 H93 M25 8 L45 88 H55 L76 8",
    "ㆿ": "M36 13 Q37 60 7 83 M60 12 Q82 42 91 83",
}

HAN = {
    "指": "M5 30 H37 M22 6 V87 Q22 94 8 90 M5 64 L38 50 M46 6 V34 Q46 42 56 42 H85 Q92 42 93 27 M46 24 L89 10 M46 94 V54 H87 V94 M46 70 H87 M46 87 H87",
    "得": "M34 6 L6 31 M37 29 L6 62 M22 46 V94 M45 10 H84 V40 H45 V10 M45 25 H84 M37 52 H95 M35 65 H95 M77 52 V87 L73 92 H62 M43 71 L56 85",
    "割": "M29 5 L37 15 M9 32 V16 H60 V32 M17 30 H51 M13 43 H54 M6 56 H62 M34 23 V56 M16 94 V66 H53 V94 M16 86 H53 M70 16 V71 M88 6 V87 Q88 94 74 90",
    "無": "M27 5 Q20 20 7 31 M20 17 H91 M7 39 H94 M8 64 H92 M23 17 V64 M41 17 V64 M59 17 V64 M77 17 V64 M19 71 L8 93 M36 71 L40 92 M58 71 L65 92 M79 71 L92 92",
    "禁": "M6 19 H46 M27 6 V47 M27 19 L6 43 M27 23 L44 38 M54 19 H94 M73 6 V47 M73 19 L52 41 M73 19 L95 43 M15 54 H85 M6 67 H94 M50 67 V89 L46 92 H34 M30 73 L9 92 M70 73 L91 92",
    "可": "M6 12 H94 M79 12 V86 Q79 94 58 90 M18 76 V33 H55 V67 H18",
    "申": "M12 81 V20 H88 V81 M12 46 H88 M12 72 H88 M50 6 V94",
    "合": "M6 42 Q30 32 50 7 Q70 32 94 42 M25 40 H75 M20 94 V55 H80 V94 M20 86 H80",
    "祝": "M16 6 L29 18 M6 26 H38 Q29 49 5 66 M22 45 V94 M23 47 L40 64 M48 11 H88 V46 H48 V11 M60 46 Q61 81 35 92 M74 46 V84 Q74 91 82 91 H89 Q94 91 94 75",
    "秘": "M38 9 L7 16 M23 13 V94 M6 33 H40 M23 34 L5 71 M23 40 L39 56 M50 38 L42 66 M58 6 L76 21 M59 28 V83 Q59 90 66 90 H76 Q83 90 84 76 M91 16 Q74 63 34 88 M85 42 L95 68",
    "営": "M19 6 L29 20 M44 5 L53 20 M80 6 L68 23 M10 42 V24 H90 V42 M27 36 H73 V54 H27 V36 M50 54 L44 66 M18 94 V66 H82 V94 M18 87 H82",
    "満": "M12 8 L27 21 M6 32 L21 45 M8 91 L26 61 M30 17 H95 M48 6 V31 M77 6 V31 M28 35 H96 M35 94 V48 H90 V87 L86 92 H76 M62 35 V78 M48 60 V78 H76 V60",
    "時": "M10 87 V15 H36 V79 H10 M10 45 H36 M45 20 H88 M65 6 V39 M40 39 H94 M40 56 H94 M78 39 V87 Q78 94 61 90 M46 64 L60 79",
    "了": "M9 14 H87 Q69 34 48 45 V84 Q48 95 25 88",
    "作": "M34 6 Q25 32 5 54 M21 33 V94 M54 6 Q49 28 35 46 M48 24 H94 M59 24 V94 M59 47 H89 M59 70 H92",
    "成": "M9 92 Q19 75 19 41 V25 H94 M19 46 H45 L42 76 L29 75 M56 6 Q60 73 83 89 Q91 96 94 72 M71 7 L85 17 M86 37 Q73 74 42 93",
    "再": "M6 11 H94 M15 94 V31 H85 V86 Q85 94 69 90 M50 11 V69 M15 49 H85 M5 69 H95",
    "生": "M29 12 Q22 32 9 46 M23 29 H89 M50 6 V88 M17 58 H85 M6 88 H94",
    "更": "M6 12 H94 M16 27 H84 V60 H16 V27 M16 43 H84 M50 12 V53 Q50 87 7 93 M19 65 Q42 89 94 91",
    "学": "M19 8 L29 23 M44 6 L53 23 M81 7 L67 28 M10 47 V29 H90 V47 M26 45 H72 L50 61 V86 Q50 94 31 90 M5 66 H95",
    "校": "M6 30 H36 M21 6 V94 M20 33 L5 71 M22 43 L37 58 M57 6 L68 20 M37 23 H94 M54 30 L36 53 M75 30 L94 52 M47 49 Q58 78 94 92 M83 49 Q73 77 33 93",
    "英": "M7 18 H93 M32 6 V30 M68 6 V30 M18 61 V38 H82 V61 M5 61 H95 M50 27 V49 Q50 79 6 93 M52 61 Q64 83 94 93",
    "音": "M42 6 L56 17 M12 19 H88 M26 22 L34 40 M74 22 L66 40 M6 40 H94 M21 94 V52 H79 V94 M21 69 H79 M21 87 H79",
    "画": "M6 11 H94 M29 26 H71 V69 H29 V26 M29 47 H71 M50 26 V69 M11 28 V94 M89 28 V94 M11 86 H89",
    "車": "M8 16 H92 M18 30 H82 V63 H18 V30 M18 46 H82 M5 77 H95 M50 6 V94",
    "気": "M29 6 Q22 23 6 38 M23 17 H93 M24 31 H81 M13 46 H75 Q75 82 88 91 Q92 94 94 73 M20 55 L61 90 M61 53 Q40 81 7 93",
    "電": "M19 10 H81 M8 42 V23 H92 V42 M50 10 V46 M17 33 H40 M17 43 H40 M60 33 H83 M60 43 H83 M17 53 H83 V78 H17 V53 M17 65 H83 M50 53 V86 Q50 92 58 92 H85 Q93 92 94 80",
    "印": "M46 7 L12 18 V88 M12 41 H43 M12 72 H45 M55 94 V14 H88 V67 Q88 74 70 71",
    "刷": "M6 90 Q14 73 14 40 V11 H57 V30 H14 M20 85 V50 H56 V81 L49 82 M38 35 V94 M69 17 V72 M87 6 V86 Q87 94 70 90",
    "込": "M10 9 L28 26 M5 41 H24 V77 M6 91 L24 77 Q36 92 94 88 M40 13 H60 Q65 56 93 73 M60 21 Q57 55 33 74",
    "読": "M11 11 H33 M5 24 H40 M10 37 H34 M10 50 H34 M10 94 V63 H35 V94 M10 86 H35 M42 17 H94 M68 6 V34 M47 33 H89 M44 61 V46 H92 V61 M59 55 Q60 83 40 93 M75 55 V85 Q75 91 82 91 H88 Q94 91 94 79",
    "書": "M20 13 H81 V39 H20 M6 26 H94 M13 50 H87 M6 61 H94 M50 5 V61 M20 94 V71 H80 V94 M20 81 H80 M20 91 H80",
    "終": "M25 6 L9 28 L23 40 M37 18 L11 55 M6 55 L39 52 M30 39 L40 60 M23 54 V94 M12 63 L6 87 M33 63 L39 82 M61 6 Q54 25 39 37 M56 16 H87 Q77 45 40 62 M49 27 Q66 49 95 58 M56 57 L79 69 M47 75 L87 93",
    "統": "M25 6 L9 28 L23 40 M37 18 L11 55 M6 55 L39 52 M30 39 L40 60 M23 54 V94 M12 63 L6 87 M33 63 L39 82 M59 5 L70 19 M40 21 H95 M65 21 L45 48 L87 44 M76 31 L94 54 M58 48 Q59 80 38 92 M76 46 V83 Q76 90 83 90 H89 Q94 90 94 77",
    "停": "M33 6 Q24 32 5 52 M20 30 V94 M57 6 L68 17 M33 18 H94 M43 29 H84 V45 H43 V29 M34 70 V55 H93 V70 M42 68 H85 M65 68 V86 Q65 94 48 90",
    "規": "M7 24 H45 M5 48 H46 M27 6 V42 Q27 77 5 92 M26 55 L44 76 M51 11 H88 V62 H51 V11 M51 28 H88 M51 45 H88 M61 62 Q61 84 37 93 M76 62 V85 Q76 91 83 91 H88 Q94 91 94 76",
    "代": "M33 6 Q23 32 5 51 M21 30 V94 M31 43 L93 33 M56 6 Q61 77 84 90 Q90 94 94 73 M72 9 L86 23",
    "版": "M13 9 V48 Q13 79 5 92 M32 6 V34 M13 34 H43 M13 54 H34 V94 M92 8 L53 16 V50 Q53 79 42 92 M53 36 H88 Q82 71 55 92 M58 36 Q66 71 95 92",
    "编": "M28 6 L9 36 L26 34 M35 21 L8 64 L34 57 M6 85 L32 75 M60 5 L70 14 M34 91 Q44 73 44 38 V18 H89 V36 H44 M48 94 V49 H91 V87 L85 91 M48 69 H91 M62 49 V92 M77 49 V92",
    "辑": "M5 22 H39 M24 6 L10 50 H39 M28 33 V94 M5 77 L41 67 M49 11 H85 V30 H49 V11 M41 42 H95 M51 42 V83 M83 42 V94 M51 55 H83 M51 68 H83 M40 85 L95 78",
    "视": "M18 7 L30 19 M6 28 H37 Q30 50 5 66 M24 47 V94 M26 48 L43 64 M48 65 V12 H87 V65 M68 26 Q70 79 36 92 M71 55 V84 Q71 91 78 91 H87 Q94 91 94 77",
    "图": "M9 94 V9 H91 V94 M9 87 H91 M42 16 Q35 29 20 38 M38 23 H71 Q56 47 17 58 M32 31 Q54 49 83 55 M41 54 L61 63 M34 68 L65 79",
    "程": "M39 9 L7 17 M23 14 V94 M5 35 H40 M22 36 L5 71 M25 43 L40 59 M48 11 H87 V34 H48 V11 M44 48 H92 M48 68 H88 M68 48 V88 M38 88 H95",
    "码": "M6 15 H41 M24 15 Q20 42 5 58 M15 92 V45 H38 V81 H15 M45 13 H82 L76 52 M55 25 L50 52 H91 L88 86 Q88 94 70 90 M43 70 H81",
    "重": "M82 7 L17 14 M6 23 H94 M17 35 H83 V62 H17 V35 M17 48 H83 M50 10 V89 M13 75 H87 M6 89 H94",
    "启": "M39 6 L54 17 M6 91 Q18 75 18 42 V22 H86 V44 H18 M32 94 V59 H84 V94 M32 86 H84",
    "机": "M6 30 H42 M24 6 V94 M23 31 L5 71 M25 40 L42 58 M35 92 Q52 80 52 49 V13 H78 V83 Q78 90 84 90 H89 Q94 90 94 75",
    "取": "M5 13 H53 M13 13 V79 M46 13 V94 M13 33 H46 M13 54 H46 M5 81 L56 70 M55 24 H89 Q84 71 50 92 M58 25 Q64 69 95 91",
    "消": "M14 7 L30 21 M7 32 L24 45 M10 92 L29 60 M41 11 L52 30 M65 6 V36 M89 11 L78 30 M42 94 V37 H87 V87 Q87 94 71 90 M42 55 H87 M42 72 H87",
    "返": "M11 7 L27 23 M5 40 H24 V78 M6 91 L24 78 Q41 91 95 88 M91 8 L44 16 V40 Q44 64 33 77 M44 33 H87 Q79 65 49 79 M54 34 Q66 65 94 78",
    "主": "M40 6 L59 20 M11 28 H89 M17 56 H83 M50 28 V87 M6 87 H94",
    "页": "M6 12 H94 M51 12 L42 28 M20 71 V29 H80 V71 M50 42 Q53 79 9 92 M56 71 L91 92",
    "面": "M6 12 H94 M47 12 L40 29 M12 94 V29 H88 V94 M12 87 H88 M34 29 V87 M66 29 V87 M34 48 H66 M34 67 H66",
    "桌": "M44 6 V29 M44 15 H85 M19 29 H81 V56 H19 V29 M19 42 H81 M6 69 H94 M50 56 V95 M43 69 Q30 84 6 91 M57 69 Q70 84 94 91",
    "系": "M86 7 L15 14 M47 13 L22 38 L59 35 M73 21 L20 59 L81 55 M69 41 L90 65 M50 57 V86 Q50 94 35 90 M31 68 L7 87 M68 68 L92 87",
    "统": "M27 6 L8 36 L26 34 M35 21 L8 64 L34 57 M6 85 L32 75 M57 6 L69 20 M39 23 H95 M64 23 L44 48 L86 44 M76 32 L94 54 M56 48 Q57 80 34 92 M75 46 V83 Q75 90 82 90 H89 Q94 90 94 77",
    "终": "M27 6 L8 36 L26 34 M35 21 L8 64 L34 57 M6 85 L32 75 M60 6 Q52 25 37 37 M55 16 H87 Q78 45 34 63 M47 26 Q64 50 96 58 M53 58 L78 70 M45 76 L85 93",
    "端": "M15 7 L26 22 M5 27 H38 M10 36 L16 72 M32 35 L24 76 M5 86 L39 73 M46 10 V29 H88 V10 M67 6 V29 M39 42 H95 M66 42 L61 56 M44 94 V56 H91 V87 L85 91 M60 56 V91 M75 56 V91",
    "行": "M35 6 Q25 23 6 32 M39 29 Q27 50 5 62 M23 47 V94 M48 15 H90 M42 41 H95 M74 41 V86 Q74 94 53 89",
    "列": "M6 13 H56 M27 13 Q24 40 6 56 M22 33 H50 Q44 74 7 92 M18 46 L38 62 M65 18 V70 M86 6 V86 Q86 94 66 90",
    "闭": "M21 6 L35 19 M13 24 V94 M40 12 H87 V87 Q87 94 72 90 M22 40 H79 M59 24 V75 Q59 83 46 79 M57 41 Q44 61 24 72",
    "門": "M11 95 V10 H42 V43 H11 M11 26 H42 M58 10 H89 V87 Q89 94 72 90 M58 10 V43 H89 M58 26 H89",
    "開": "M10 95 V9 H41 V38 H10 M10 23 H41 M58 9 H90 V87 Q90 94 77 90 M58 9 V38 H90 M58 23 H90 M23 50 H76 M20 66 H79 M39 50 Q40 80 25 89 M62 50 V90",
    "閉": "M10 95 V9 H41 V38 H10 M10 23 H41 M58 9 H90 V87 Q90 94 77 90 M58 9 V38 H90 M58 23 H90 M21 55 H79 M60 43 V85 H48 M57 55 Q42 74 21 82",
    "一": "M7 50 H93",
    "二": "M17 23 H83 M8 78 H92",
    "三": "M13 16 H87 M20 48 H80 M7 83 H93",
    "四": "M11 92 V15 H89 V92 M11 83 H89 M39 15 Q39 54 18 64 M60 15 V51 Q60 58 67 58 H83",
    "五": "M13 14 H87 M44 14 L32 84 M17 43 H74 V84 M7 84 H93",
    "六": "M44 7 L56 24 M6 32 H94 M36 48 L11 89 M63 48 L89 88",
    "七": "M6 48 L94 32 M39 6 V77 Q39 86 48 86 H81 Q90 86 90 68",
    "八": "M36 21 Q33 66 8 88 M57 13 Q67 68 92 87",
    "九": "M11 32 H70 L66 77 Q66 86 74 86 H84 Q91 86 91 68 M39 6 Q39 70 8 90",
    "十": "M6 38 H94 M50 6 V94",
    "日": "M18 94 V11 H82 V94 M18 48 H82 M18 85 H82",
    "月": "M8 92 Q23 76 23 43 V11 H81 V86 Q81 94 61 90 M23 37 H81 M23 61 H81",
    "山": "M50 7 V83 M12 29 V92 M12 83 H88 M88 29 V92",
    "水": "M8 34 H35 Q31 64 6 79 M49 6 V87 Q49 94 30 90 M50 29 Q65 62 93 79 M85 19 L61 44",
    "火": "M50 6 Q53 73 7 91 M51 37 Q58 76 93 90 M13 24 L26 47 M87 21 L70 46",
    "木": "M7 32 H93 M50 6 V94 M47 32 Q36 61 6 80 M53 32 Q68 63 94 79",
    "金": "M5 38 Q34 27 50 7 Q66 26 95 38 M25 37 H75 M12 55 H88 M50 37 V88 M20 63 L33 81 M80 63 L67 81 M6 88 H94",
    "土": "M12 38 H88 M50 6 V84 M6 84 H94",
    "人": "M50 7 Q47 66 7 91 M48 28 Q62 73 93 91",
    "大": "M7 36 H93 M50 6 Q50 71 7 91 M51 36 Q62 74 93 90",
    "小": "M50 6 V86 Q50 94 32 89 M28 31 Q22 55 7 73 M72 31 L93 72",
    "中": "M13 71 V26 H87 V71 M13 61 H87 M50 6 V94",
    "口": "M13 91 V15 H87 V91 M13 83 H87",
    "田": "M12 93 V12 H88 V93 M12 49 H88 M50 12 V86 M12 86 H88",
    "工": "M13 17 H87 M50 17 V83 M6 83 H94",
    "上": "M44 7 V85 M44 35 H84 M6 85 H94",
    "下": "M6 15 H94 M44 15 V94 M49 37 L83 61",
    "左": "M6 27 H94 M41 6 Q35 59 6 81 M34 50 H87 M59 50 V86 M21 86 H94",
    "右": "M6 27 H94 M43 6 Q34 50 6 68 M33 93 V48 H82 V93 M33 85 H82",
    "本": "M7 30 H93 M50 6 V94 M46 30 Q34 59 6 76 M54 30 Q68 60 94 76 M28 73 H72",
    "王": "M13 14 H87 M18 48 H82 M50 14 V85 M6 85 H94",
    "天": "M14 14 H86 M7 42 H93 M50 14 Q50 75 7 91 M52 42 Q61 75 93 91",
    "空": "M44 5 L54 17 M11 40 V21 H89 V40 M40 29 L16 49 M59 29 L83 49 M19 57 H81 M50 57 V86 M6 86 H94",
    "开": "M12 13 H88 M6 44 H94 M33 13 V44 Q33 79 10 92 M69 13 V94",
    "关": "M25 7 L38 24 M74 7 L61 24 M12 29 H88 M6 54 H94 M50 29 Q50 79 6 92 M52 54 Q62 82 94 91",
    "文": "M43 5 L55 21 M6 27 H94 M26 27 Q40 75 93 91 M74 27 Q61 74 7 91",
    "件": "M31 6 Q23 32 6 50 M21 29 V94 M47 14 Q45 33 33 46 M43 30 H90 M32 58 H95 M65 6 V94",
    "心": "M19 38 L8 76 M35 26 V77 Q35 87 46 87 H67 Q77 87 77 68 M42 8 L64 30 M78 37 L94 68",
    "字": "M44 5 L54 17 M11 39 V21 H89 V39 M25 40 H74 L50 57 V85 Q50 94 32 90 M6 63 H94",
    "国": "M10 94 V10 H90 V94 M10 87 H90 M22 26 H78 M25 48 H75 M50 26 V71 M62 54 L73 64 M20 71 H80",
    "体": "M30 6 Q23 28 5 48 M20 29 V94 M32 30 H94 M63 6 V94 M60 30 Q50 57 29 74 M66 30 Q76 57 95 74 M44 73 H82",
    "打": "M6 30 H42 M26 6 V87 Q26 94 11 90 M5 64 L43 49 M44 17 H95 M71 17 V86 Q71 94 52 90",
    "保": "M29 6 Q21 32 5 49 M19 29 V94 M40 38 V11 H84 V38 H40 M30 54 H95 M62 38 V94 M59 54 Q49 76 29 87 M65 54 Q79 77 95 86",
    "存": "M6 23 H94 M43 6 Q33 44 5 65 M23 46 V94 M42 41 H84 L64 56 V87 Q64 94 49 90 M32 64 H95",
    "入": "M33 8 Q57 66 93 90 M49 41 Q32 78 7 90",
    "出": "M17 14 V42 H83 V14 M50 6 V86 M11 57 V93 M11 86 H89 M89 57 V93",
    "具": "M24 71 V10 H76 V71 M24 25 H76 M24 40 H76 M24 55 H76 M6 71 H94 M37 78 L11 93 M63 78 L89 93",
    "用": "M7 92 Q16 77 16 53 V11 H85 V86 Q85 94 68 90 M16 36 H85 M16 61 H85 M50 11 V91",
    "自": "M48 5 L40 17 M18 94 V18 H82 V94 M18 41 H82 M18 64 H82 M18 87 H82",
    "目": "M19 93 V10 H81 V93 M19 35 H81 M19 61 H81 M19 86 H81",
    "白": "M48 6 L39 21 M16 93 V21 H84 V93 M16 54 H84 M16 86 H84",
    "名": "M39 6 Q27 25 9 35 M31 17 H79 Q58 52 6 63 M26 29 L44 43 M30 94 V56 H84 V94 M30 86 H84",
    "新": "M24 6 L32 17 M6 21 H54 M15 25 L21 41 M45 25 L38 41 M5 43 H54 M7 59 H52 M30 43 V87 L20 90 M18 65 L6 84 M40 65 L50 78 M91 8 L62 16 V53 Q62 78 49 92 M62 40 H96 M81 40 V94",
    "建": "M7 14 H28 L12 41 H29 Q27 75 6 93 M9 56 Q24 90 57 90 H95 M41 16 H84 V44 H41 M33 30 H95 M37 57 H89 M33 70 H93 M62 6 V83",
    "設": "M18 6 L28 15 M5 23 H41 M10 37 H37 M10 50 H37 M11 94 V64 H37 V86 H11 M43 41 Q55 35 55 11 H79 V32 Q79 37 94 34 M44 49 H86 Q79 80 43 92 M51 50 Q61 80 95 92",
    "设": "M13 7 L31 24 M6 39 H25 V85 L43 69 M39 41 Q53 35 53 11 H78 V32 Q78 37 94 34 M42 49 H86 Q79 80 39 92 M48 50 Q61 80 95 92",
    "置": "M12 24 V9 H88 V24 H12 M37 9 V24 M63 9 V24 M6 36 H94 M50 24 V47 M23 90 V47 H77 V90 M23 58 H77 M23 69 H77 M23 80 H77 M6 91 H94",
    "定": "M44 5 L54 17 M11 39 V21 H89 V39 M21 41 H79 M51 41 V85 M51 62 H86 M29 52 Q24 78 7 93 M24 67 Q42 92 94 88",
    "語": "M18 6 L28 15 M5 23 H40 M10 37 H36 M10 50 H36 M11 94 V64 H36 V86 H11 M45 11 H92 M63 11 L56 48 M46 29 H83 V48 M41 48 H96 M49 94 V62 H86 V94 M49 86 H86",
    "言": "M41 6 L57 15 M6 22 H94 M18 36 H82 M18 50 H82 M19 94 V64 H81 V94 M19 86 H81",
    "计": "M13 7 L31 24 M6 39 H25 V85 L43 69 M39 40 H95 M67 6 V94",
    "計": "M18 6 L28 15 M5 23 H41 M10 37 H37 M10 50 H37 M11 94 V64 H37 V86 H11 M43 40 H95 M69 6 V94",
    "力": "M8 31 H86 Q86 78 79 88 Q77 93 57 89 M47 6 Q47 70 7 92",
    "子": "M16 13 H82 L50 39 V85 Q50 94 29 89 M6 50 H94",
    "回": "M10 94 V10 H90 V94 M10 86 H90 M32 65 V32 H68 V65 H32",
    "正": "M12 14 H88 M51 14 V86 M51 46 H85 M22 36 V86 M6 86 H94",
    "止": "M52 6 V86 M52 38 H88 M22 30 V86 M6 86 H94",
    "分": "M38 7 Q25 31 6 42 M62 7 Q75 30 94 42 M20 44 H77 Q76 85 71 90 H54 M43 44 Q40 78 12 92",
    "全": "M5 39 Q35 26 50 7 Q65 26 95 39 M22 39 H78 M17 62 H83 M50 39 V87 M6 87 H94",
    "不": "M9 14 H91 M57 14 Q38 51 6 66 M50 27 V94 M62 38 L93 65",
    "无": "M15 14 H85 M6 41 H94 M46 14 Q46 73 7 92 M55 41 V78 Q55 88 65 88 H82 Q91 88 91 69",
    "有": "M6 23 H94 M43 6 Q32 41 5 60 M30 94 V40 H80 V87 Q80 94 64 90 M30 57 H80 M30 73 H80",
    "午": "M32 6 L12 38 M25 21 H85 M6 51 H94 M51 21 V94",
    "年": "M31 6 L11 35 M24 19 H88 M22 68 V41 H84 M6 68 H94 M57 19 V94",
}


assert not set(extra) & set(HAN)
HAN.update(extra)
from engineering import more as technical
assert not set(technical) & set(HAN)
HAN.update(technical)
from interface import create
new_ui=create(HAN)
HAN.update(new_ui)
from vocabulary import create as make_vocab, examples
vocabulary=make_vocab(HAN)
HAN.update(vocabulary)
from lexicon import create as make_lexicon, examples as current
lexicon=make_lexicon(HAN)
HAN.update(lexicon)
assert len(lexicon)==720
from extension import create as extend, examples as lines
more=extend(HAN)
HAN.update(more)
from atelier import create as compose,local,combine,special,extend_ja
fresh=compose(HAN)
HAN.update(fresh)

extend_ja(HAN)
# Carry regional masters into new compound glyphs.
for tag,alts in local.items():
    alts0 = {**HAN,**special,'訁':HAN['言'],'釒':HAN['金'],**alts}
    for line in Path(__file__).with_name('familias.txt').read_text().splitlines():
        c,op,a,b=line
        if a in alts or b in alts:
            d=combine(op,a,b,alts0[a],alts0[b])
            if d!=HAN[c]:alts[c]=alts0[c]=d
from estructuras import extend as construct
extra20=construct(HAN,local)
HAN.update(extra20)
from trazos21 import add
extra21=add(HAN,local)
HAN.update(extra21)
series=''.join(extra21)
joyo2010=Path(__file__).with_name("joyo2010.txt").read_text().strip()
assert len(set(joyo2010))==len(joyo2010)==2136
assert set(joyo2010)<=set(HAN)
assert len(set(series)&set(joyo2010))==192
def blocks(seq):
    return [seq[i:i+20] for i in range(0,len(seq),20)]
exercise=lines+Path(__file__).with_name("textos.txt").read_text().splitlines()+Path(__file__).with_name("frases20.txt").read_text().splitlines()+Path(__file__).with_name("frases21.txt").read_text().splitlines()+blocks(series)+blocks("".join(extra20))+blocks("".join(fresh))+blocks("".join(more))+current+blocks("".join(lexicon))
assert set(vocabulary) <= set("".join(examples))

class Strokes(BasePen):
    def __init__(self, pen, width, scale, dx, dy, aspect=1):
        self.aspect = aspect
        super().__init__(None)
        self.pen = pen
        self.w = width / 2
        self.scale, self.dx, self.dy = scale, dx, dy
        self.points = []

    def _moveTo(self, p):
        self.points = [p]

    def _lineTo(self, p):
        if self.points[-1] != p:
            self.points.append(p)

    def _curveToOne(self, p, q, r):
        a = self.points[-1]
        for i in range(1, 21):
            t = i / 20
            u = 1 - t
            self._lineTo(
                tuple(
                    u**3 * x + 3 * u * u * t * y + 3 * u * t * t * z + t**3 * w
                    for x, y, z, w in zip(a, p, q, r)
                )
            )

    def _qCurveToOne(self, p, q):
        a = self.points[-1]
        for i in range(1, 13):
            t = i / 12
            self._lineTo(
                tuple(
                    (1 - t) ** 2 * x + 2 * t * (1 - t) * y + t * t * z
                    for x, y, z in zip(a, p, q)
                )
            )

    def _endPath(self):
        points = [
            (x * self.scale * self.aspect + self.dx, y * self.scale + self.dy)
            for x, y in self.points
        ]
        ns = []
        for (x, y), (a, b) in zip(points, points[1:]):
            size = math.hypot(a - x, b - y)
            ns.append(((b - y) / size, (x - a) / size))
        # Bisect joins and clip excessively sharp mitres.
        left = []
        right = []
        for (x, y), (a, b), (c, d) in zip(points, [ns[0]] + ns, ns + [ns[-1]]):
            k = self.w / max(0.45, 1 + a * c + b * d)
            u, v = k * (a + c), k * (b + d)
            left.append((x + u, y + v))
            right.append((x - u, y - v))
        for i, (x, y) in enumerate(left + right[::-1]):
            (self.pen.lineTo if i else self.pen.moveTo)(
                (round(x * 10), round(850 - y * 10))
            )
        self.pen.closePath()

    _closePath = _endPath


def make(key, path, scale=1, dx=0, dy=0, mark="", half=False):
    p = TTGlyphPen(None)
    width = (
        (5.4 if path.count("M") >= 8 else 6.4 if path.count("M") >= 5 else 7.3)
        if key in HAN
        else 7.6
    )
    if key in new_ui or key in vocabulary or key in lexicon:
        width = 4.65 if key in "警藏曜谢製達駅暮" else 5.25 if path.count("M") >= 10 else 5.85 if path.count("M") >= 6 else 6.3
    if key in more:
        strokes = path.count("M")
        width = 4.12 if strokes>=16 else 4.62 if strokes>=12 else 5.1 if strokes>=9 else 5.75 if strokes>=6 else 6.35
    if key=="邰":dx+=0.4
    if key in "刍绉诌辽陥":dx-=0.8
    if key in fresh or key in extra20 or key in extra21:
        strokes = path.count("M")
        width = 3.8 if strokes>=19 else 4.12 if strokes>=16 else 4.52 if strokes>=12 else 5.04 if strokes>=9 else 5.72 if strokes>=6 else 6.35
    if key in extra21:
        width=min(width,3.35 if strokes>=21 else 3.65 if strokes>=17 else 4.1 if strokes>=13 else 4.6 if strokes>=10 else 5.2)
    if mark:
        scale, dx, dy = 0.845, 1, 13
    # Compress the skeleton before expanding it, so halfwidth stems
    # retain enough weight at UI sizes.
    if half:
        parse_path(path, Strokes(p, 5.6, scale, dx * 0.46 + 2, dy, 0.46))
    else:
        parse_path(path, Strokes(p, width, scale, dx, dy))
    if mark:
        sign = (
            "M69 10 L78 23 M81 6 L90 19"
            if mark == "\u3099"
            else "M82 7 C94 7 94 25 82 25 C70 25 70 7 82 7"
        )
        parse_path(sign, Strokes(p, 5.4, 1, 0, 0))
    g = p.glyph()
    if g.numberOfContours:
        g.flags[0] |= 0x40
    return g


def build():
    basic = {**KATA, **HIRA, **HAN, **SIGNS, **ZHUYIN, **EXTENDED, **TONES}
    shapes = {c: make(c, d) for c, d in basic.items()}
    small = dict(
        zip(
            "ぁぃぅぇぉっゃゅょゎゕゖァィゥェォッャュョヮヵヶ",
            "あいうえおつやゆよわかけアイウエオツヤユヨワカケ",
            strict=True,
        )
    )
    for c, base in {**small, **PHONETIC}.items():
        shapes[c] = make(c, basic[base], 0.745, 12.75, 22)
    for final, origin in zip("ㆴㆵㆶㆷㆻ", "ㄅㄉㄎㄏㄍ", strict=True):
        shapes[final] = make(final, basic[origin], 0.64, 18, 28)
    for cp in range(0x3041, 0x3100):
        c = chr(cp)
        form = unicodedata.normalize("NFD", c)
        if len(form) == 2 and form[0] in basic and form[1] in "\u3099\u309a":
            shapes[c] = make(c, basic[form[0]], mark=form[1])
    halves = set(map(chr, range(0xFF61, 0xFFA0)))
    for c in sorted(halves):
        base = unicodedata.normalize("NFKC", c)
        if c in "ﾞﾟ":
            shapes[c] = make(
                c,
                "M7 12 L18 29 M24 7 L35 24"
                if c == "ﾞ"
                else "M21 7 C37 7 37 31 21 31 C5 31 5 7 21 7",
            )
            continue
        if base in small:
            shapes[c] = make(c, basic[small[base]], 0.745, 12.75, 22, half=True)
        else:
            shapes[c] = make(c, basic[base], half=True)

    # Decomposed kana normally compose in the shaper. For combinations
    # without an NFC form (e.g. Ainu small PU), give the marks zero advance.
    marks = {
        "\u3099": "M72 4 L81 17 M85 2 L94 15",
        "\u309a": "M85 2 C96 2 96 18 85 18 C74 18 74 2 85 2",
    }
    for c, path in marks.items():
        shapes[c] = make(c, path, dx=-100)
    cmap = {ord(c): "uni%04X" % ord(c) for c in sorted(shapes)}
    glyphs = {
        ".notdef": make("", "M14 92 V8 H86 V92 H14 M14 8 L86 92"),
        "space": TTGlyphPen(None).glyph(),
        "uni3000": TTGlyphPen(None).glyph(),
    }
    glyphs.update({n: shapes[chr(c)] for c, n in cmap.items()})
    cmap[32] = "space"
    cmap[0x3000] = "uni3000"
    advances = {
        cmap[ord(c)]: (0 if c in marks else 500 if c in halves or c in TONES else 1000)
        for c in shapes
    }
    advances["space"] = 500
    features = ["feature locl { script hani;"]
    for tag,alts in local.items():
        features.append('language '+tag+' exclude_dflt;')
        for c,d in alts.items():
            n=cmap[ord(c)];alt=n+'.'+tag
            g=make(c,d)
            assert g.numberOfContours
            if tuple(g.coordinates)==tuple(glyphs[n].coordinates):continue
            glyphs[alt]=g
            features.append(f'sub {n} by {alt};')
    features.append('} locl;')
    print("Regional alternates",len(glyphs)-len(cmap)-1)
    fb = FontBuilder(1000, isTTF=True)
    fb.setupGlyphOrder(list(glyphs))
    fb.setupCharacterMap(cmap)
    fb.setupGlyf(glyphs)
    fb.setupHorizontalMetrics(
        {n: (advances.get(n, 1000), g.xMin) for n, g in glyphs.items()}
    )
    fb.setupHorizontalHeader(ascent=970, descent=-260)
    family = "Nodalia Arco CJK Preview"
    ps = "NodaliaArcoCJKPreview-Regular"
    fb.setupNameTable(
        {
            "familyName": family,
            "styleName": "Regular",
            "fullName": family + " Regular",
            "psName": ps,
            "uniqueFontIdentifier": "0.210;NODA;" + ps,
            "version": "Version 0.210",
            "copyright": "Copyright 2026 The Nodalia Project Authors",
            "licenseDescription": "SIL Open Font License 1.1",
            "licenseInfoURL": "https://openfontlicense.org",
        }
    )
    fb.setupOS2(
        sTypoAscender=970,
        sTypoDescender=-260,
        sTypoLineGap=0,
        usWinAscent=970,
        usWinDescent=260,
        fsSelection=0x40,
        achVendID="NODA",
    )
    fb.setupPost()
    bases = " ".join(
        name
        for cp, name in cmap.items()
        if 0x3041 <= cp <= 0x3096 or 0x30A1 <= cp <= 0x30FA or 0x31F0 <= cp <= 0x31FF
    )
    addOpenTypeFeaturesFromString(
        fb.font,
        """
        languagesystem DFLT dflt;
        languagesystem kana dflt;
        languagesystem hani dflt;
        languagesystem hani ZHS;
        languagesystem hani JAN;
        markClass [uni3099 uni309A] <anchor -150 750> @voice;
        feature mark {
           pos base [%s] <anchor 850 750> mark @voice;
        } mark;
    """
        % bases + " ".join(features),
    )
    fb.font["head"].created = fb.font["head"].modified = 3881001600
    fb.font["head"].fontRevision = 0.21
    fb.font.recalcTimestamp = False
    out = Path("cjk-preview")
    out.mkdir(exist_ok=True)
    for fmt in ("ttf", "woff", "woff2"):
        fb.font.flavor = None if fmt == "ttf" else fmt
        path = out / (ps + "." + fmt)
        fb.font.save(path)
        f = TTFont(path, checkChecksums=2)
        assert f.getBestCmap() == cmap and "GPOS" in f
        for c in shapes:
            g = f["glyf"][cmap[ord(c)]]
            assert (
                g.numberOfContours > 0
                and (-1000 if c in marks else 0)
                <= g.xMin
                < g.xMax
                <= advances[cmap[ord(c)]]
                and -200 <= g.yMin < g.yMax <= 890
            ), (c, g.xMin, g.xMax, g.yMin, g.yMax)
            assert f["hmtx"][cmap[ord(c)]][0] == advances[cmap[ord(c)]]
    labels = exercise + examples + [
        "接続　切断　通信　無線　接続中　接続先　回線　送信　受信",
        "连接　断开　通信　无线　连接中　发送　接收　网络　在线",
        "再起動　起動　電源　電源を切る　終了　通知　警告　注意",
        "重新启动　电源　关机　通知　警告　注意　消息　安装　卸载",
        "登録　確認　認証　許可　拒否　保存先　共有　公開　非公開",
        "登录　注册　确认　认证　许可　拒绝　密码　共享　公开",
        "表示　非表示　削除　追加　変更　詳細　情報　選択　設定",
        "显示　隐藏　删除　添加　更改　详细　信息　选择　设置",
        "送る　戻る　前へ　次へ　入出力　編集　複製　保存　保存中",
        "返回　下一步　上一步　打开　关闭　编辑　复制　保存　保存中",
        "写真　動画　音声　再生　停止　録音　画像　音楽　音量",
        "照片　视频　声音　播放　停止　录音　图像　音乐　音量",
        "中国語　日本語　英語　漢字　文字　言語　文字列　書体",
        "中文　日语　英语　汉字　文字　语言　字符串　字体",
        "今日　明日　昨日　年間　毎日　休日　月曜日　火曜日　水曜日",
        "本日　明天　昨天　每天　日期　时间　小时　分钟　星期五",
        "友達　会社　仕事　生活　学校　先生　学生　大学　東京　京都",
        "朋友　公司　工作　生活　学校　老师　学生　大学　北京　上海",
        "你好　我们　我的文件　欢迎　谢谢　用户　名字",
        "私の名前　自分　言葉　会話　電話　メール　住所",
        "名字　自己　对话　电话　邮件　地址　主页",
        "地図　地名　都市　大阪　日本　中国　旅行　駅",
        "地图　城市　中国　日本　旅行　车站",
        "公共交通　入口　出口　店　銀行　本局",
        "公共交通　门口　入口　出口　店　银行　邮局",

        "机械　信息　用户　材料　定义　速度　正负　中央　单位",
        "操作　選択　検索　戻る　進む　画像　移動　番号　記録　電池",
        "操作　选择　搜索　图像　移动　电池　复制　粘贴　宽度",
        "測定　測量　测量　密度　質量　质量　重量　加速度　力学　体積　体积",
        "容積　容积　電力　気圧　气压　熱量　热量　尺度　比率　重力",
        "計算　数値　直線　曲線　半径　直径　面積　速度　圧力　温度",
        "计算　数值　直线　曲线　半径　直径　面积　速度　压力　温度",
        "工程　模型　材料　分析　結果　単位　座標　角度　風速　流量",
        "工程　模型　材料　分析　结果　单位　坐标　角度　风速　流量",
        "文件夹　复制　显示　输入　输出　导入　导出　开始　网格　图层",
        "自動　手動　自动　手动　長方形　図形　中文　日语　日付　引用　反面",
        "時間　时间　午前　午後　今日　今月　今年　一秒　半分",
        "上下左右　前后　前後　東西南北　东西南北　方向　内外",
        "手入力　表示　書式　文字色　初日　赤　青　黒　黑",
        "画面　全面　安全　平面　直角　千円　百元",
        "次回　先週　今週　周一　夜間　同時　別名　長文　長年",
        "文件　打开　保存　关闭　新建　设置　字体　中文",
        "编辑　视图　工具　代码　终端　系统　重启　取消",
        "日本語　ファイル　ノダリア　アルコ　ツール　設定",
        "ひらがな　カタカナ　プレビュー　がっこう　こんにちは",
        "新規作成　読込　印刷　更新　再生停止　終了　時",
        "ㄓㄨㄥ　ㄨㄣˊ　ㄋㄧˇ　ㄏㄠˇ　ㄗˋ",
        "アイヌ　アㇱㇼ　ㇷ゚　人々",
        "ﾌｧｲﾙ　ﾉﾀﾞﾘｱ　ﾌﾟﾚﾋﾞｭｰ",
    ]
    print("lines",len(exercise))
    for label in labels + [
        "".join(c for c in shapes if c not in marks),
        "か\u3099は\u309aト\u3099",
    ]:
        run = json.loads(shape(out / (ps + ".ttf"), [label])[0])
        if "ㇷ゚" in label:
            assert all(g["dx"] == 0 for g in run if g["g"] == "uni309A")
        expected = [cmap[ord(c)] for c in unicodedata.normalize("NFC", label)]
        assert [g["g"] for g in run] == expected, (
            label[:15],
            [
                (i, a["g"], b)
                for i, (a, b) in enumerate(zip(run, expected))
                if a["g"] != b
            ][:6],
        )
        assert all(g["ax"] == advances.get(g["g"], 1000) for g in run), label[:15]
    for lo, hi in [
        (0x3099, 0x30FF),
        (0x3105, 0x312F),
        (0x31A0, 0x31BF),
        (0x31F0, 0x31FF),
        (0xFF61, 0xFF9F),
    ]:
        assert set(range(lo, hi + 1)) <= cmap.keys()
    assert set(map(chr, range(0x3041, 0x3097))) <= shapes.keys()
    assert set(map(chr, range(0x30A1, 0x30FB))) <= shapes.keys()
    seen={}
    for c,g in shapes.items():
        key=tuple(g.coordinates)
        if key in seen:print('COLLISION',seen[key],c)
        seen[key]=c
    assert len(seen)==len(shapes)
    print(
        len(cmap),
        "mapped,",
        len(HAN),
        "Han,",
        sum(0x3041 <= u <= 0x3096 for u in cmap),
        "hiragana,",
        sum(0x30A1 <= u <= 0x30FA for u in cmap),
        "katakana",
    )
    lines = labels[:]
    for group in (
        HIRA,
        KATA,
        ZHUYIN,
        TONES,
        SIGNS,
        HAN,
        sorted(shapes.keys() - basic.keys()),
    ):
        chars = "".join(group)
        lines.extend(chars[i : i + 23] for i in range(0, len(chars), 23))
    (out / "repertoire.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    build()
    Path("new.txt").write_text(series+"\n",encoding="utf-8")

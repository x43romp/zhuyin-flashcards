#!/usr/bin/env python3
"""
build_dict.py — builds zhuyin-dict.js from the TSV sources in dict-src/.

Usage:
    python3 build_dict.py          # rebuild zhuyin-dict.js
    python3 build_dict.py --check  # validate only (no write)

Source TSV format (one character per line, TAB separated):

    <char>\t<pinyin with tone marks>

Lines starting with '#' are comments. Files are loaded in the order listed
in SOURCES below; a character already contributed by an earlier file is
skipped (lowest band wins), so later dictionaries can only ADD characters.

The pinyin -> zhuyin conversion is rule-based (convert_syllable below).
Every run validates the converter against three known-good suites:
  1. the 37 example words of the app's DECK (index.html),
  2. the practice test set (吳卓源精神分裂),
  3. ~130 common/high-frequency characters covering every tricky rule
     (ye -> ㄝ, er -> ㄦ, yu -> ㄩ, j/q/x + u = ü, n/l + ü, zhi/zi silent i,
      ong/iong, ui/iu/un, w/y series, bare finals, ...).
Unknown syllables raise an error, so gaps are caught at build time.
"""

import os
import re
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC_DIR = os.path.join(ROOT, "dict-src")
OUT = os.path.join(ROOT, "zhuyin-dict.js")

# Load order matters: earlier files win on duplicate characters.
SOURCES = ["test-set.tsv", "tocfl-novice.tsv", "tocfl-band-a.tsv",
           "tocfl-band-b.tsv", "tocfl-band-c.tsv"]

# --------------------------------------------------------------------------
# pinyin -> zhuyin conversion
# --------------------------------------------------------------------------

TONED = {
    "ā": 1, "á": 2, "ǎ": 3, "à": 4,
    "ē": 1, "é": 2, "ě": 3, "è": 4,
    "ī": 1, "í": 2, "ǐ": 3, "ì": 4,
    "ō": 1, "ó": 2, "ǒ": 3, "ò": 4,
    "ū": 1, "ú": 2, "ǔ": 3, "ù": 4,
    "ǖ": 1, "ǘ": 2, "ǚ": 3, "ǜ": 4,
    "ń": 1, "ň": 3, "ǹ": 4,
}
STRIP = {}
for a, b in [("ā","a"),("á","a"),("ǎ","a"),("à","a"),
             ("ē","e"),("é","e"),("ě","e"),("è","e"),
             ("ī","i"),("í","i"),("ǐ","i"),("ì","i"),
             ("ō","o"),("ó","o"),("ǒ","o"),("ò","o"),
             ("ū","u"),("ú","u"),("ǔ","u"),("ù","u"),
             ("ǖ","ü"),("ǘ","ü"),("ǚ","ü"),("ǜ","ü"),
             ("ń","n"),("ň","n"),("ǹ","n")]:
    STRIP[a] = b

# plain final -> bopomofo symbols (no tone mark; tone is typed separately)
FINAL = {
    "a": "ㄚ", "o": "ㄛ", "e": "ㄜ", "ê": "ㄝ",
    "ai": "ㄞ", "ei": "ㄟ", "ao": "ㄠ", "ou": "ㄡ",
    "an": "ㄢ", "en": "ㄣ", "ang": "ㄤ", "eng": "ㄥ", "er": "ㄦ",
    "i": "ㄧ", "ia": "ㄧㄚ", "ie": "ㄧㄝ", "iao": "ㄧㄠ", "iu": "ㄧㄡ",
    "ian": "ㄧㄢ", "in": "ㄧㄣ", "iang": "ㄧㄤ", "ing": "ㄧㄥ", "iong": "ㄩㄥ",
    "u": "ㄨ", "ua": "ㄨㄚ", "uo": "ㄨㄛ", "uai": "ㄨㄞ", "ui": "ㄨㄟ",
    "uan": "ㄨㄢ", "un": "ㄨㄣ", "uang": "ㄨㄤ", "ueng": "ㄨㄥ", "ong": "ㄨㄥ",
    "ü": "ㄩ", "üe": "ㄩㄝ", "üan": "ㄩㄢ", "ün": "ㄩㄣ",
}

# y/w glides are pinyin orthography for i/u/ü initials; handled explicitly
Y_FINAL = {
    "i": "ㄧ", "a": "ㄧㄚ", "ia": "ㄧㄚ", "e": "ㄝ", "ai": "ㄧㄞ", "ao": "ㄧㄠ", "ou": "ㄧㄡ",
    "an": "ㄧㄢ", "in": "ㄧㄣ", "ang": "ㄧㄤ", "ing": "ㄧㄥ", "o": "ㄧㄛ",
    "u": "ㄩ", "ue": "ㄩㄝ", "un": "ㄩㄣ", "uan": "ㄩㄢ", "ong": "ㄩㄥ",
}
W_FINAL = {
    "u": "ㄨ", "a": "ㄨㄚ", "o": "ㄨㄛ", "ai": "ㄨㄞ", "ei": "ㄨㄟ",
    "an": "ㄨㄢ", "en": "ㄨㄣ", "ang": "ㄨㄤ", "eng": "ㄨㄥ",
}

INITIAL = {
    "b": "ㄅ", "p": "ㄆ", "m": "ㄇ", "f": "ㄈ",
    "d": "ㄉ", "t": "ㄊ", "n": "ㄋ", "l": "ㄌ",
    "g": "ㄍ", "k": "ㄎ", "h": "ㄏ",
    "j": "ㄐ", "q": "ㄑ", "x": "ㄒ",
    "zh": "ㄓ", "ch": "ㄔ", "sh": "ㄕ", "r": "ㄖ",
    "z": "ㄗ", "c": "ㄘ", "s": "ㄙ",
}
# initials whose bare "i" final is silent (zhi/chi/shi/ri/zi/ci/si)
SILENT_I = {"zh", "ch", "sh", "r", "z", "c", "s"}
# longest first so zh/ch/sh win over z/c/s
INITIAL_ORDER = ["zh", "ch", "sh", "b", "p", "m", "f", "d", "t", "n", "l",
                 "g", "k", "h", "j", "q", "x", "r", "z", "c", "s"]

# manual overrides for oddballs (interjections etc.)
# 呢 ne is pronounced like ㄝ (not ㄜ), unlike 訥 nè
OVERRIDES = {"ne": "ㄋㄝ"}


def tone_of(py):
    for ch in py:
        if ch in TONED:
            return TONED[ch]
    return 0


def strip_tones(py):
    return "".join(STRIP.get(c, c) for c in py).lower()


def convert_syllable(py):
    """pinyin syllable (with tone marks) -> zhuyin symbols without tone mark."""
    base = strip_tones(py)
    if not base:
        return None
    if base in OVERRIDES:
        return OVERRIDES[base]

    if base[0] == "y":
        rest = base[1:]
        if rest in Y_FINAL:
            return Y_FINAL[rest]
        return None
    if base[0] == "w":
        rest = base[1:]
        if rest in W_FINAL:
            return W_FINAL[rest]
        return None

    for ini in INITIAL_ORDER:
        if base.startswith(ini):
            fin = base[len(ini):]
            # zhi/chi/shi/ri/zi/ci/si: the written "i" is silent
            if fin in ("", "i") and ini in SILENT_I:
                return INITIAL[ini]
            if fin == "":
                return None  # b/p/m/f/... cannot stand alone
            if ini in ("j", "q", "x"):
                # after j/q/x a written "u" is really ü
                fin = {"u": "ü", "un": "ün", "ue": "üe", "uan": "üan"}.get(fin, fin)
            if fin in FINAL:
                return INITIAL[ini] + FINAL[fin]
            return None
    # zero initial, bare final
    if base in FINAL:
        return FINAL[base]
    return None


def convert(py):
    zy = convert_syllable(py)
    return zy


# --------------------------------------------------------------------------
# validation suites
# --------------------------------------------------------------------------

DECK_WORDS = [  # (pinyin, expected zhuyin) — the 37 app DECK example words
    ("bā", "ㄅㄚ"), ("pá", "ㄆㄚ"), ("mā", "ㄇㄚ"), ("fēi", "ㄈㄟ"),
    ("dà", "ㄉㄚ"), ("tā", "ㄊㄚ"), ("nǐ", "ㄋㄧ"), ("lái", "ㄌㄞ"),
    ("gǒu", "ㄍㄡ"), ("kàn", "ㄎㄢ"), ("hǎo", "ㄏㄠ"), ("jī", "ㄐㄧ"),
    ("qī", "ㄑㄧ"), ("xī", "ㄒㄧ"), ("zhōng", "ㄓㄨㄥ"), ("chī", "ㄔ"),
    ("shū", "ㄕㄨ"), ("rì", "ㄖ"), ("zì", "ㄗ"), ("cuò", "ㄘㄨㄛ"),
    ("sì", "ㄙ"), ("a", "ㄚ"), ("ò", "ㄛ"), ("é", "ㄜ"),
    ("yē", "ㄝ"), ("ài", "ㄞ"), ("bēi", "ㄅㄟ"), ("bāo", "ㄅㄠ"),
    ("lóu", "ㄌㄡ"), ("shān", "ㄕㄢ"), ("mén", "ㄇㄣ"), ("máng", "ㄇㄤ"),
    ("dēng", "ㄉㄥ"), ("ér", "ㄦ"), ("yī", "ㄧ"), ("wǔ", "ㄨ"),
    ("yú", "ㄩ"),
]

PRACTICE_SET = [  # the 吳卓源精神分裂 test sentence
    ("wú", "ㄨ"), ("zhuó", "ㄓㄨㄛ"), ("yuán", "ㄩㄢ"), ("jīng", "ㄐㄧㄥ"),
    ("shén", "ㄕㄣ"), ("fēn", "ㄈㄣ"), ("liè", "ㄌㄧㄝ"),
]

COMMON = [  # common characters covering every tricky conversion rule
    ("de", "ㄉㄜ"), ("shì", "ㄕ"), ("zài", "ㄗㄞ"), ("yǒu", "ㄧㄡ"),
    ("wǒ", "ㄨㄛ"), ("nǐ", "ㄋㄧ"), ("hǎo", "ㄏㄠ"), ("tā", "ㄊㄚ"),
    ("men", "ㄇㄣ"), ("shuō", "ㄕㄨㄛ"), ("huà", "ㄏㄨㄚ"), ("guó", "ㄍㄨㄛ"),
    ("rén", "ㄖㄣ"), ("zhōng", "ㄓㄨㄥ"), ("xīn", "ㄒㄧㄣ"), ("yuè", "ㄩㄝ"),
    ("shuǐ", "ㄕㄨㄟ"), ("huǒ", "ㄏㄨㄛ"), ("shān", "ㄕㄢ"), ("shí", "ㄕ"),
    ("tián", "ㄊㄧㄢ"), ("tǔ", "ㄊㄨ"), ("jīn", "ㄐㄧㄣ"), ("mù", "ㄇㄨ"),
    ("lín", "ㄌㄧㄣ"), ("sēn", "ㄙㄣ"), ("mǎ", "ㄇㄚ"), ("niǎo", "ㄋㄧㄠ"),
    ("yú", "ㄩ"), ("mén", "ㄇㄣ"), ("rì", "ㄖ"), ("xīng", "ㄒㄧㄥ"),
    ("qī", "ㄑㄧ"), ("míng", "ㄇㄧㄥ"), ("liàng", "ㄌㄧㄤ"), ("zǎo", "ㄗㄠ"),
    ("wǎn", "ㄨㄢ"), ("chī", "ㄔ"), ("hē", "ㄏㄜ"), ("shuì", "ㄕㄨㄟ"),
    ("kàn", "ㄎㄢ"), ("lái", "ㄌㄞ"), ("qù", "ㄑㄩ"), ("duō", "ㄉㄨㄛ"),
    ("shǎo", "ㄕㄠ"), ("xiǎo", "ㄒㄧㄠ"), ("shàng", "ㄕㄤ"), ("xià", "ㄒㄧㄚ"),
    ("zuǒ", "ㄗㄨㄛ"), ("yòu", "ㄧㄡ"), ("qián", "ㄑㄧㄢ"), ("hòu", "ㄏㄡ"),
    ("dōng", "ㄉㄨㄥ"), ("xī", "ㄒㄧ"), ("nán", "ㄋㄢ"), ("běi", "ㄅㄟ"),
    ("tiān", "ㄊㄧㄢ"), ("dì", "ㄉㄧ"), ("yě", "ㄝ"), ("le", "ㄌㄜ"),
    ("ne", "ㄋㄝ"), ("ma", "ㄇㄚ"), ("ba", "ㄅㄚ"), ("ya", "ㄧㄚ"),
    ("èr", "ㄦ"), ("liǎng", "ㄌㄧㄤ"), ("bàn", "ㄅㄢ"), ("fēn", "ㄈㄣ"),
    ("shí", "ㄕ"), ("miǎo", "ㄇㄧㄠ"), ("diǎn", "ㄉㄧㄢ"), ("xiàn", "ㄒㄧㄢ"),
    ("gēn", "ㄍㄣ"), ("yàng", "ㄧㄤ"), ("me", "ㄇㄜ"), ("shén", "ㄕㄣ"),
    ("xiē", "ㄒㄧㄝ"), ("zhè", "ㄓㄜ"), ("nà", "ㄋㄚ"), ("shuí", "ㄕㄨㄟ"),
    ("hé", "ㄏㄜ"), ("wèi", "ㄨㄟ"), ("yīn", "ㄧㄣ"), ("guǒ", "ㄍㄨㄛ"),
    ("shì", "ㄕ"), ("qíng", "ㄑㄧㄥ"), ("xiǎng", "ㄒㄧㄤ"), ("dào", "ㄉㄠ"),
    ("lù", "ㄌㄨ"), ("jiā", "ㄐㄧㄚ"), ("xué", "ㄒㄩㄝ"), ("shēng", "ㄕㄥ"),
    ("yì", "ㄧ"), ("sī", "ㄙ"), ("niàn", "ㄋㄧㄢ"), ("qì", "ㄑㄧ"),
    ("qián", "ㄑㄧㄢ"), ("yín", "ㄧㄣ"), ("tiě", "ㄊㄧㄝ"), ("tóng", "ㄊㄨㄥ"),
    ("gāng", "ㄍㄤ"), ("piào", "ㄆㄧㄠ"), ("chē", "ㄔㄜ"), ("zhàn", "ㄓㄢ"),
    ("jī", "ㄐㄧ"), ("chǎng", "ㄔㄤ"), ("guǎn", "ㄍㄨㄢ"), ("diàn", "ㄉㄧㄢ"),
    ("fàn", "ㄈㄢ"), ("cài", "ㄘㄞ"), ("chá", "ㄔㄚ"), ("mǐ", "ㄇㄧ"),
    ("ròu", "ㄖㄡ"), ("dàn", "ㄉㄢ"), ("bēi", "ㄅㄟ"), ("bāo", "ㄅㄠ"),
    # tricky-rule coverage
    ("jū", "ㄐㄩ"), ("qù", "ㄑㄩ"), ("xū", "ㄒㄩ"), ("jūn", "ㄐㄩㄣ"),
    ("xún", "ㄒㄩㄣ"), ("qún", "ㄑㄩㄣ"), ("jué", "ㄐㄩㄝ"), ("quē", "ㄑㄩㄝ"),
    ("xuān", "ㄒㄩㄢ"), ("xióng", "ㄒㄩㄥ"), ("jiǒng", "ㄐㄩㄥ"), ("qióng", "ㄑㄩㄥ"),
    ("nǚ", "ㄋㄩ"), ("lǜ", "ㄌㄩ"), ("nüè", "ㄋㄩㄝ"), ("lüè", "ㄌㄩㄝ"),
    ("nuǎn", "ㄋㄨㄢ"), ("luàn", "ㄌㄨㄢ"), ("yuán", "ㄩㄢ"), ("yún", "ㄩㄣ"),
    ("yòng", "ㄩㄥ"), ("huì", "ㄏㄨㄟ"), ("duì", "ㄉㄨㄟ"), ("tuǐ", "ㄊㄨㄟ"),
    ("guì", "ㄍㄨㄟ"), ("liù", "ㄌㄧㄡ"), ("jiǔ", "ㄐㄧㄡ"), ("xiū", "ㄒㄧㄡ"),
    ("qiū", "ㄑㄧㄡ"), ("lún", "ㄌㄨㄣ"), ("hūn", "ㄏㄨㄣ"), ("wèn", "ㄨㄣ"),
    ("cūn", "ㄘㄨㄣ"), ("sūn", "ㄙㄨㄣ"), ("zūn", "ㄗㄨㄣ"), ("zhǔn", "ㄓㄨㄣ"),
    ("chūn", "ㄔㄨㄣ"), ("shùn", "ㄕㄨㄣ"), ("rùn", "ㄖㄨㄣ"), ("gùn", "ㄍㄨㄣ"),
    ("kūn", "ㄎㄨㄣ"), ("zhī", "ㄓ"), ("zī", "ㄗ"), ("cī", "ㄘ"),
    ("zhā", "ㄓㄚ"), ("chuā", "ㄔㄨㄚ"), ("shuā", "ㄕㄨㄚ"),
    ("jiān", "ㄐㄧㄢ"), ("jiàng", "ㄐㄧㄤ"), ("xiāng", "ㄒㄧㄤ"),
    ("miàn", "ㄇㄧㄢ"), ("quān", "ㄑㄩㄢ"), ("xuán", "ㄒㄩㄢ"),
    ("wā", "ㄨㄚ"), ("wō", "ㄨㄛ"), ("wài", "ㄨㄞ"), ("wáng", "ㄨㄤ"),
    ("wēng", "ㄨㄥ"), ("yō", "ㄧㄛ"), ("nè", "ㄋㄜ"), ("gē", "ㄍㄜ"),
    ("ké", "ㄎㄜ"), ("hóu", "ㄏㄡ"), ("fó", "ㄈㄛ"), ("mō", "ㄇㄛ"),
]
# remove de-duplicated pinyin keys (keep first)
_seen = set()
COMMON_UNIQUE = []
for py, zy in COMMON:
    key = strip_tones(py)
    if key not in _seen:
        _seen.add(key)
        COMMON_UNIQUE.append((py, zy))


def run_validation():
    errors = []
    suites = [("DECK words", DECK_WORDS), ("practice set", PRACTICE_SET),
              ("common chars", COMMON_UNIQUE)]
    n = 0
    valid_symbols = set("ㄅㄆㄇㄈㄉㄊㄋㄌㄍㄎㄏㄐㄑㄒㄓㄔㄕㄖㄗㄘㄙ"
                        "ㄚㄛㄜㄝㄞㄟㄠㄡㄢㄣㄤㄥㄦㄧㄨㄩ")
    for name, cases in suites:
        for py, want in cases:
            n += 1
            got = convert(py)
            if got is None:
                errors.append(f"[{name}] {py}: unconvertible syllable")
                continue
            if got != want:
                errors.append(f"[{name}] {py}: expected {want!r}, got {got!r}")
            bad = [c for c in got if c not in valid_symbols]
            if bad:
                errors.append(f"[{name}] {py}: invalid symbols {bad!r} in {got!r}")
    return errors, n


# --------------------------------------------------------------------------
# TSV loading + emission
# --------------------------------------------------------------------------

PY_RE = re.compile(r"^[A-Za-zāáǎàēéěèīíǐìōóǒòūúǔùǖǘǚǜüńňǹ]+$")


def load_sources():
    """-> list of (section_name, [(char, py), ...]) in SOURCES order."""
    sections = []
    seen = set()
    skipped = []
    for fname in SOURCES:
        path = os.path.join(SRC_DIR, fname)
        if not os.path.exists(path):
            print(f"WARNING: missing source file {path}", file=sys.stderr)
            continue
        entries = []
        with open(path, encoding="utf-8") as f:
            for ln, line in enumerate(f, 1):
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                parts = line.split("\t")
                if len(parts) < 2:
                    raise SystemExit(f"{fname}:{ln}: expected 'char<TAB>pinyin', got {line!r}")
                ch, py = parts[0].strip(), parts[1].strip()
                if len(ch) != 1:
                    raise SystemExit(f"{fname}:{ln}: entry is not a single character: {ch!r}")
                if not PY_RE.match(py):
                    raise SystemExit(f"{fname}:{ln}: bad pinyin {py!r}")
                if ch in seen:
                    skipped.append((fname, ln, ch))
                    continue
                seen.add(ch)
                entries.append((ch, py))
        sections.append((fname, entries))
    return sections, skipped


def emit(sections):
    lines = []
    lines.append("/* ============================================================================")
    lines.append(" * zhuyin-dict.js — Zhuyin (Bopomofo) dictionary for the practice keyboard.")
    lines.append(" *")
    lines.append(" * Generated by build_dict.py — DO NOT EDIT BY HAND.")
    lines.append(" * To add or change entries, edit the TSV files in dict-src/")
    lines.append(" * (one character per line: <char><TAB><pinyin with tone marks>)")
    lines.append(" * and run:  python3 build_dict.py")
    lines.append(" *")
    lines.append(" * Entry format:")
    lines.append(' *   "字": { py: "zì", zy: "ㄗ" }')
    lines.append(" *     py — pinyin with tone marks; the app derives the tone key from this")
    lines.append(" *     zy — Bopomofo initial+final WITHOUT the tone mark")
    lines.append(" *          (the tone is typed separately with the tone keys)")
    lines.append(" *")
    lines.append(" * Polyphonic characters carry their most common reading.")
    lines.append(" * ========================================================================== */")
    lines.append('"use strict";')
    lines.append("")
    lines.append("const ZHUYIN_DICT = {")
    for fname, entries in sections:
        lines.append(f"  /* ---- {fname[:-4].replace('-', ' ')} ---- */")
        for ch, py in sorted(entries, key=lambda e: e[0]):
            zy = convert(py)
            lines.append(f'  "{ch}": {{ py: "{py}", zy: "{zy}" }},')
        lines.append("")
    lines.append("};")
    return "\n".join(lines) + "\n"


def main():
    check_only = "--check" in sys.argv
    errors, n = run_validation()
    if errors:
        print(f"VALIDATION FAILED ({len(errors)} errors):", file=sys.stderr)
        for e in errors[:40]:
            print("  " + e, file=sys.stderr)
        sys.exit(1)
    print(f"converter validated: {n} known-good cases, 0 errors")

    sections, skipped = load_sources()
    total = sum(len(e) for _, e in sections)
    print(f"sources: {len(sections)} file(s), {total} unique characters")
    if skipped:
        print(f"  skipped {len(skipped)} duplicate(s) already contributed earlier:",
              ", ".join(f"{c}({f})" for f, _, c in skipped[:12])
              + (" ..." if len(skipped) > 12 else ""))

    # validate every emitted entry converts cleanly
    for fname, entries in sections:
        for ch, py in entries:
            zy = convert(py)
            if zy is None:
                print(f"BUILD FAILED: {fname}: {ch} ({py}) -> unconvertible",
                      file=sys.stderr)
                sys.exit(1)

    if check_only:
        print("check OK (no write)")
        return
    out = emit(sections)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(out)
    print(f"wrote {OUT} ({len(out.encode('utf-8'))} bytes, {total} entries)")


if __name__ == "__main__":
    main()
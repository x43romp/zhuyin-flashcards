#!/usr/bin/env python3
"""
extract_tocfl.py — extract character sets + readings from the official
SC-TOP TOCFL 華語八千詞表 (2024-09 edition) into dict-src/*.tsv files.

Requires: pip3 install pypinyin openpyxl

Source (official, published by SC-TOP / 國家華語測驗推動工作委員會):
    https://tocfl.edu.tw/tocfl/assets/files/vocabulary/8000zhuyin_202409.zip
The ZIP contains 華語八千詞表20240923.xlsx: one sheet per level, columns
任務領域/詞彙/漢語拼音/詞類. Each sheet lists the NEW words of that level:

    sheet                          band        CEFR   words
    準備級一級 (Novice 1)           Novice      <A1     160
    準備級二級 (Novice 2)           Novice      <A1     234
    入門級   (Level 1)              Band A      A1      347
    基礎級   (Level 2)              Band A      A2      485
    進階級   (Level 3)              Band B      B1     1173
    高階級   (Level 4)              Band B      B2     2342
    流利級   (Level 5)              Band C      C1     2776
                                          total       7517

Usage:
    python3 extract_tocfl.py novice   -> dict-src/tocfl-novice.tsv
    python3 extract_tocfl.py band-a   -> dict-src/tocfl-band-a.tsv
    python3 extract_tocfl.py band-b   -> dict-src/tocfl-band-b.tsv
    python3 extract_tocfl.py band-c   -> dict-src/tocfl-band-c.tsv
    python3 extract_tocfl.py --all    -> all four

The xlsx is cached under ~/.hermes/cache/scratch/tocfl8000/data/ and
re-downloaded when missing.

Reading selection, per character (first valid candidate wins):
  1. CORRECTIONS below — hand-adjudicated fixes for the handful of entries
     where the official list's own pinyin is a typo or a misaligned cell,
     and for pypinyin standalone readings that are wrong (子/匙/仔/嗯...).
  2. the official list's pinyin for single-character entries (the list's
     own annotation; paren notes and variant cells resolved). Multi-syllable
     values (misaligned cells like 聲->"shēngyīn") are rejected automatically
     because they don't convert as a single syllable.
  3. standalone pypinyin most-common reading.
Polyphonic characters therefore carry the official list's own annotation when
it has one, otherwise the most common dictionary reading. Every final reading
is validated with the build_dict.py converter (fail-closed) and reported
against Unihan kMandarin.
"""
import collections
import glob
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
SCRATCH = os.path.expanduser("~/.hermes/cache/scratch")
XLSX_DIR = os.path.join(SCRATCH, "tocfl8000", "data")
ZIP_URL = "https://tocfl.edu.tw/tocfl/assets/files/vocabulary/8000zhuyin_202409.zip"
UNIHAN = os.path.join(SCRATCH, "unihan_tocfl", "Unihan_Readings.txt")

BANDS = {
    "novice": ("tocfl-novice.tsv",
               "TOCFL Novice — 準備級一級(Novice 1) + 準備級二級(Novice 2), CEFR below A1",
               ["準備級一級(Novice 1)", "準備級二級(Novice 2)"]),
    "band-a": ("tocfl-band-a.tsv",
               "TOCFL Band A — 入門級(Level 1, A1) + 基礎級(Level 2, A2)",
               ["入門級(Level 1)", "基礎級(Level 2)"]),
    "band-b": ("tocfl-band-b.tsv",
               "TOCFL Band B — 進階級(Level 3, B1) + 高階級(Level 4, B2)",
               ["進階級(Level 3)", "高階級(Level 4)"]),
    "band-c": ("tocfl-band-c.tsv",
               "TOCFL Band C — 流利級(Level 5, C1)",
               ["流利級(Level 5)"]),
}
ALL_SHEETS = [s for _, _, sheets in BANDS.values() for s in sheets]

# Hand-adjudicated reading fixes (see reading-selection notes in the docstring).
# Group A: official single-char pinyin is a typo / not a reading of the char.
# Group B: official annotation is a secondary colloquial or neutral-tone
#          reading where the standard head reading is more useful.
# Group C: pypinyin standalone is wrong and the official list has no entry.
CORRECTIONS = {
    # A — official typos
    "墳": "fén",  # official said "mù"
    "翻": "fān",  # official said "yì"
    "賜": "cì",   # official said "sì"
    "艘": "sōu",  # official said "sāo"
    "噸": "dūn",  # official said "dùn"
    "叔": "shū",  # official said "shú"
    "擲": "zhì",  # official said "zhí"
    "頗": "pō",   # official said "pǒ"
    "髮": "fà",   # official said "fǎ"
    "錫": "xī",   # official said "xí"
    "喂": "wèi",  # official said "wéi"
    "倆": "liǎ",  # official said "liǎng" (that is 兩's reading)
    "噢": "ō",    # official said "yǔ"
    "喲": "yō",   # official said "yāo"
    "崖": "yá",   # official said "yái" (variant)
    "期": "qī",   # official said "qí" (both Level 3 and Level 4; every context
                  # usage — 星期/學期/日期/期間 — reads qī; Unihan agrees)
    "觀": "guān", # official said "guàn" (obsolete 宮門 Two-Towers reading);
                  # the modern head reading is guān
    "播": "bō",   # official said "bò" — not a reading of 播 at all
    "匹": "pǐ",   # official said "pī" at Level 4 (its own Level 5 entry has
                  # the correct "pĭ"); 匹 only reads pǐ
    "擊": "jī",   # official said "jí"; 擊 only reads jī
    "鈾": "yóu",  # official said "yòu"; 鈾 only reads yóu
    # B — official secondary/colloquial/neutral; head reading preferred
    "熟": "shú",  # official said shóu (colloquial)
    "血": "xuè",  # official said xiě (colloquial); xuè is the written reading
    "粘": "zhān", # official said nián (= 黏); zhān is the primary modern reading
    "率": "lǜ",   # official said shuài; lǜ dominates modern written usage
    "沈": "shěn", # official said chén; modern 沈 is the surname Shěn
    "個": "gè",   # official said "ge" (neutral); head reading gè
    "得": "dé",   # official said "de" (complement particle); head reading dé
    "著": "zhù",  # official said "zhe" (aspect particle); head reading zhù
    "差": "chā",  # official said "cha" (toneless); head reading chā
    # C — pypinyin standalone wrong, no official entry
    "子": "zǐ",   # pypinyin said "zi" (suffix-only reading)
    "嗯": "en",   # pypinyin said "ń" (unconvertible); list annotates ˙ㄣ
    "匙": "chí",  # pypinyin said "shi" (only in 鑰匙); head reading chí
    "仔": "zǐ",   # pypinyin said "zǎi"; correct reading is zǐ (仔细)
    "瘩": "da",   # pypinyin said "dā"; the list's own 疙瘩 cell is "gēda"
                  # (neutral da), and Unihan agrees
}


def normalize_pinyin(s):
    """Official-list pinyin -> standard tone-marked pinyin.

    The list spells 3rd tone with breves on a/i/o/u (and a caron on e,
    inconsistently), carries zero-width spaces, stray alphas, and occasional
    parenthetical notes. Normalize all of it away.
    """
    if s is None:
        return ""
    s = str(s)
    s = s.replace("\u200b", "")          # zero-width spaces
    s = s.replace("\u0251", "a")         # stray alpha (kànjiɑn)
    s = s.replace("\u0103", "ǎ")         # a-breve  -> a-caron
    s = s.replace("\u012d", "ǐ")         # i-breve  -> i-caron
    s = s.replace("\u014f", "ǒ")         # o-breve  -> o-caron
    s = s.replace("\u016d", "ǔ")         # u-breve  -> u-caron
    s = re.sub(r"[（(][^）)]*[）)]", "", s)   # paren notes (shàng(miàn))
    return s.strip()


def pick_single_variant(py_cell):
    """For single-character entries: choose the shortest variant.

    Cells look like 'bàba/bà', 'jiějie/jiě', 'shàng(miàn)'. A single syllable
    is never longer than the multi-syllable variants here.
    """
    norm = normalize_pinyin(py_cell)
    variants = [v.strip() for v in norm.split("/") if v.strip()]
    if not variants:
        return ""
    return min(variants, key=len)


def strip_paren(s):
    prev = None
    while prev != s:
        prev = s
        s = re.sub(r"[（(][^）)]*[）)]", "", s)
    return s


def is_pure_cjk(s):
    return bool(s) and all(0x4E00 <= ord(c) <= 0x9FFF or 0x3400 <= ord(c) <= 0x4DBF
                           for c in s)


def load_kmandarin():
    km = collections.defaultdict(set)
    if not os.path.exists(UNIHAN):
        return None
    with open(UNIHAN, encoding="utf-8") as f:
        for line in f:
            if not line.startswith("U+"):
                continue
            parts = line.rstrip("\n").split("\t")
            if len(parts) < 3 or parts[1] != "kMandarin":
                continue
            ch = chr(int(parts[0][2:], 16))
            for r in parts[2].split(" "):
                if r:
                    km[ch].add(r)
    return km


def find_xlsx():
    got = glob.glob(os.path.join(XLSX_DIR, "*.xlsx"))
    if got:
        return got[0]
    os.makedirs(XLSX_DIR, exist_ok=True)
    zpath = os.path.join(SCRATCH, "tocfl_8000.zip")
    if not os.path.exists(zpath):
        print(f"downloading {ZIP_URL} ...")
        subprocess.run(["curl", "-sL", "-o", zpath, "--max-time", "180", ZIP_URL], check=True)
    subprocess.run(["ditto", "-x", "-k", zpath, XLSX_DIR], check=True)
    for p in glob.glob(os.path.join(XLSX_DIR, "**", "*.xlsx"), recursive=True):
        if os.path.dirname(os.path.abspath(p)) != os.path.abspath(XLSX_DIR):
            import shutil
            shutil.move(p, XLSX_DIR)
    got = glob.glob(os.path.join(XLSX_DIR, "*.xlsx"))
    if not got:
        raise SystemExit("xlsx not found after extraction")
    return got[0]


def collect(wb):
    """-> (band_chars per sheet, ordered unique chars, single-char official pinyin)."""
    band_chars = {}
    official = {}
    all_chars, seen = [], set()
    for name in ALL_SHEETS:
        ws = wb[name]
        rows = list(ws.iter_rows(values_only=True))
        hdr = [str(h) if h is not None else "" for h in rows[0]]
        vcol = next((i for i, h in enumerate(hdr) if "詞彙" in h or "Vocabulary" in h), None)
        pcol = next((i for i, h in enumerate(hdr) if "拼音" in h or "Pinyin" in h), None)
        if vcol is None:
            raise SystemExit(f"no vocabulary column in sheet {name}")
        chars, chars_seen = [], set()
        for row in rows[1:]:
            if vcol >= len(row) or row[vcol] is None:
                continue
            cell = str(row[vcol]).strip()
            if not cell:
                continue
            for variant in re.split(r"[/、]", strip_paren(cell)):
                variant = variant.strip()
                if not variant:
                    continue
                cs = [c for c in variant
                      if 0x4E00 <= ord(c) <= 0x9FFF or 0x3400 <= ord(c) <= 0x4DBF]
                if not cs:
                    continue
                if len(cs) == 1 and pcol is not None and pcol < len(row) and row[pcol]:
                    v = pick_single_variant(row[pcol])
                    if v:
                        official.setdefault(cs[0], v)
                for c in cs:
                    if c not in chars_seen:
                        chars_seen.add(c)
                        chars.append(c)
                    if c not in seen:
                        seen.add(c)
                        all_chars.append(c)
        band_chars[name] = chars
    return band_chars, all_chars, official


def main():
    args = sys.argv[1:]
    if not args or args[0] in ("-h", "--help"):
        print(__doc__)
        return
    which = list(BANDS) if args[0] == "--all" else [args[0]]

    xlsx = find_xlsx()
    print("xlsx:", xlsx)

    import openpyxl
    from pypinyin import pinyin as py_pinyin, Style
    sys.path.insert(0, ROOT)
    import build_dict
    km = load_kmandarin()
    print("kMandarin loaded:", len(km) if km else "UNAVAILABLE")

    wb = openpyxl.load_workbook(xlsx, read_only=True, data_only=True)
    band_chars, all_chars, official = collect(wb)
    print(f"corpus: {len(all_chars)} unique characters, "
          f"{len(official)} with official single-char pinyin")

    final, source, unresolved = {}, {}, []
    for c in all_chars:
        candidates = []
        if c in CORRECTIONS:
            candidates.append(("correction", CORRECTIONS[c]))
        if c in official:
            candidates.append(("official", official[c]))
        g = py_pinyin(c, style=Style.TONE)
        sa = g[0][0] if g and g[0] else ""
        if sa and sa != c:
            candidates.append(("standalone", sa))
        chosen = None
        for src, py in candidates:
            if build_dict.PY_RE.match(py) and build_dict.convert(py) is not None:
                chosen = (src, py)
                break
        if chosen is None:
            unresolved.append(c)
            continue
        final[c], source[c] = chosen[1], chosen[0]

    if unresolved:
        print(f"!! {len(unresolved)} characters unresolved (no valid reading): "
              + " ".join(unresolved))

    by_src = collections.Counter(source.values())
    print("reading sources:", dict(by_src))
    fixed = [(c, source[c], final[c]) for c in all_chars if c in CORRECTIONS and c in final]
    if fixed:
        print(f"corrections applied ({len(fixed)}):")
        for c, src, py in fixed:
            print(f"  {c}: {py} ({src})")

    # Unihan cross-report (informational — Unihan kMandarin is not exhaustive)
    notes = []
    for c in all_chars:
        if c not in final or km is None or c not in km:
            continue
        py = final[c]
        if py in km[c]:
            continue
        base = build_dict.strip_tones(py)
        if any(build_dict.strip_tones(r) == base for r in km[c]):
            notes.append((c, py, f"toneless differs (Unihan {sorted(km[c])})"))
        else:
            notes.append((c, py, f"not in Unihan (Unihan {sorted(km[c])})"))
    if notes:
        print(f"\nUnihan review ({len(notes)}) — informational:")
        for c, py, n in notes:
            print(f"  {c} {py}: {n}")

    for key in which:
        out_name, desc, sheets = BANDS[key]
        chars = []
        seen = set()
        for s in sheets:
            for c in band_chars[s]:
                if c not in seen:
                    seen.add(c)
                    chars.append(c)
        rows = [(c, final[c]) for c in chars if c in final]

        out = os.path.join(ROOT, "dict-src", out_name)
        with open(out, "w", encoding="utf-8") as f:
            f.write(f"# {desc}\n")
            f.write("# Source: SC-TOP 華語八千詞表 2024-09 edition (official TOCFL vocabulary)\n")
            f.write("# https://tocfl.edu.tw/tocfl/assets/files/vocabulary/8000zhuyin_202409.zip\n")
            f.write(f"# Extracted by extract_tocfl.py: {len(rows)} characters.\n")
            f.write("# Readings: official single-char annotation when available,\n")
            f.write("# otherwise the most common reading; hand fixes in CORRECTIONS.\n")
            for ch, py in rows:
                f.write(f"{ch}\t{py}\n")
        print(f"\n=== {key}: wrote {out} ({len(rows)} entries)")
    wb.close()


if __name__ == "__main__":
    main()
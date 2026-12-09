#!/usr/bin/env python3
"""
build_tocfl_data.py — build tocfl-data.js for the TOCFL vocabulary page.

Sources (all offline / baked):
  * SC-TOP 華語八千詞表 2024-09 (official TOCFL word list) — words, pinyin,
    parts of speech, and the 任務領域 Context category (Novice 1..Level 2).
  * CC-CEDICT (CC BY-SA 4.0) — English translations. Attribution required.

Outputs tocfl-data.js:
  const TOCFL_DATA = {
    levels: [...],            // 7 official level names
    words:  [{w,py,zy,en,pos,cat,lvl}, ...],   // one per vocabulary entry
    charLvl: {char: lvlIdx},  // first level a character appears in
  };

Zhuyin is derived from the OFFICIAL pinyin (authoritative) by splitting each
word's concatenated pinyin into exactly (number of characters) syllables via a
DP that only accepts syllables build_dict.convert can render, then applying the
tone mark. This keeps pinyin and zhuyin perfectly consistent.
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
import build_dict as bd
from extract_tocfl import normalize_pinyin, strip_paren

import openpyxl

XLSX = "/Users/romp/Downloads/華語八千詞(內含注音字型檔) 2/華語八千詞表20240923.xlsx"
CEDICT = os.path.expanduser("~/.hermes/cache/scratch/cedict.txt")
OUT = os.path.join(ROOT, "tocfl-data.js")

LEVEL_SHEETS = [
    ("準備級一級(Novice 1)", "Novice 1"),
    ("準備級二級(Novice 2)", "Novice 2"),
    ("入門級(Level 1)", "Level 1"),
    ("基礎級(Level 2)", "Level 2"),
    ("進階級(Level 3)", "Level 3"),
    ("高階級(Level 4)", "Level 4"),
    ("流利級(Level 5)", "Level 5"),
]
LEVEL_NAMES = [en for _, en in LEVEL_SHEETS]

# Official 任務領域 Context -> English category label
CONTEXT_EN = {
    "個人資料": "People & Personal",
    "教育": "Education",
    "旅行": "Travel",
    "房屋與家庭、環境": "Home & Environment",
    "購物": "Shopping",
    "飲食": "Food & Drink",
    "閒暇時間、娛樂": "Leisure & Entertainment",
    "與他人的關係": "Relationships",
    "健康及身體照護": "Health & Body",
    "工作": "Work",
    "日常生活": "Daily Life",
    "其他": "Other",
}

# Hand translations for the handful of CC-CEDICT misses (variant chars &
# colloquial phrases). Keep short and learner-friendly.
MANUAL = {
    "汙染": "pollution",
    "還要": "still need to",
    "好了": "okay; all right",
    "說起來": "speaking of",
    "走走": "take a walk",
    "鈕扣": "button",
    "算帳": "settle an account",
    "吸菸": "to smoke (tobacco)",
    "台階": "steps; flight of stairs",
    "轉帳": "bank transfer",
}

TONE_MARK = {1: "", 2: "ˊ", 3: "ˇ", 4: "ˋ", 0: "˙"}


def load_zhuyin_dict():
    """Parse the validated per-character dictionary (zhuyin-dict.js) used as
    the last-resort zhuyin source when an official pinyin cell is unusable.
    The file is JS, not strict JSON (inner keys are unquoted), so regex it."""
    with open(os.path.join(ROOT, "zhuyin-dict.js"), encoding="utf-8") as f:
        src = f.read()
    d = {}
    for m in re.finditer(r'"([^"]+)":\s*\{\s*py:\s*"([^"]*)",\s*zy:\s*"([^"]*)"\s*\}', src):
        d[m.group(1)] = {"py": m.group(2), "zy": m.group(3)}
    return d


ZHUYIN_DICT = load_zhuyin_dict()


# ---------------------------------------------------------------- CC-CEDICT
def load_cedict():
    ced = {}
    with open(CEDICT, encoding="utf-8") as f:
        for line in f:
            if line.startswith("#") or not line.strip():
                continue
            m = re.match(r"^(\S+)\s+(\S+)\s+\[([^\]]+)\]\s+/(.*)/\s*$", line.strip())
            if not m:
                continue
            trad, simp, _py, gloss = m.groups()
            gl = [g.strip() for g in gloss.split("/") if g.strip()]
            if not gl:
                continue
            ced[trad] = gl
            if simp != trad:
                ced.setdefault(simp, gl)
    return ced


def clean_gloss(gl):
    """First gloss, trimmed, for a compact 'meaning' field."""
    if not gl:
        return ""
    g = gl[0]
    g = re.sub(r"\[[^\]]*\]", "", g).strip()   # drop bracketed pos markers
    g = re.sub(r"\s+", " ", g)
    return g


# ---------------------------------------------------------------- DP splitter
def _syl_ok(syl):
    return bd.convert_syllable(syl) is not None


def split_pinyin(toned, n):
    """Split toned pinyin into exactly n convertible syllables (DP).

    Returns a list of n syllables, or None if impossible.
    """
    s = toned
    N = len(s)
    memo = {}

    def rec(pos, remaining):
        if remaining == 0:
            return [] if pos == N else None
        if pos >= N:
            return None
        key = (pos, remaining)
        if key in memo:
            return memo[key]
        result = None
        for L in range(1, 7):
            if pos + L > N:
                break
            syl = s[pos:pos + L]
            if _syl_ok(syl):
                sub = rec(pos + L, remaining - 1)
                if sub is not None:
                    result = [syl] + sub
                    break
        memo[key] = result
        return result

    return rec(0, n)


def zhuyin_from_pinyin(toned, n):
    """-> tone-marked zhuyin string (syllables space-separated), or None."""
    syls = split_pinyin(toned, n)
    if syls is None:
        return None
    out = []
    for syl in syls:
        zy = bd.convert_syllable(syl)
        if zy is None:
            return None
        tone = bd.tone_of(syl)
        out.append(zy + TONE_MARK[tone])
    return " ".join(out)


def char_fallback_zhuyin(chars):
    """Last-resort zhuyin: per-character readings from the validated dictionary."""
    out = []
    for c in chars:
        e = ZHUYIN_DICT.get(c)
        if not e:
            return None
        out.append(e["zy"] + TONE_MARK[bd.tone_of(e.get("py", ""))])
    return " ".join(out)


def compute_zhuyin(py, n, chars):
    """Official pinyin cell may hold '/'-variants (bàba/bà). Try each variant
    and return zhuyin only if it segments into exactly n convertible syllables;
    otherwise None (the caller decides on a fallback)."""
    if py and n > 0:
        for v in [x.strip() for x in py.split("/") if x.strip()]:
            zy = zhuyin_from_pinyin(v, n)
            if zy is not None:
                return zy
    return None


# ---------------------------------------------------------------- categories
# Best-effort semantic categories for Level 3-5 words (the official list only
# provides a 任務領域 Context for Novice 1..Level 2). First matching rule wins,
# so specific domains are listed before broad ones. Approximate by design.
CATEGORY_RULES = [
    ("Food & Drink", ["food", "eat", "drink", "rice", "noodle", "meat", "vegetable", "fruit",
                      "tea", "coffee", "cook", "meal", "breakfast", "lunch", "dinner", "hungry",
                      "delicious", "restaurant", "kitchen", "taste", "flavor", "soup", "bread",
                      "egg", "milk", "wine", "beer", "salt", "sugar", "dish", "menu", "recipe",
                      "ingredient", "cuisine", "snack", "dessert", "beverage", "alcohol"]),
    ("Travel", ["travel", "trip", "airport", "hotel", "train", "bus", "ticket", "journey",
                "flight", "station", "tourist", "luggage", "vacation", "border", "passport",
                "drive", "vehicle", "traffic", "platform", "departure", "arrival", "voyage",
                "cruise", "itinerary", "guide", "sightseeing", "transportation", "commute"]),
    ("Work", ["work", "job", "company", "business", "office", "meeting", "salary",
                       "manager", "employee", "career", "profession", "earn", "employ",
                       "industry", "project", "client", "contract", "resume", "interview",
                       "retire", "labor", "factory", "occupation", "colleague", "boss",
                       "staff", "employment", "unemployment", "promotion", "resign",
                       "entrepreneur", "freelance", "shift", "overtime"]),
    ("Health & Body", ["health", "body", "doctor", "hospital", "medicine", "sick", "disease",
                       "pain", "treatment", "illness", "patient", "cure", "injury", "virus",
                       "therapy", "clinic", "nurse", "symptom", "blood", "heart", "lung",
                       "cancer", "diabetes", "surgery", "vaccine", "epidemic", "nutrition",
                       "exercise", "fitness", "mental health", "pharmacy", "dentist"]),
    ("Education", ["study", "school", "learn", "teacher", "student", "exam", "class",
                   "education", "knowledge", "university", "degree", "lesson", "homework",
                   "professor", "campus", "subject", "diploma", "graduate", "library",
                   "curriculum", "semester", "academic", "scholarship", "tuition", "quiz",
                   "grade", "mentor", "tutor", "enroll", "graduation", "alumni"]),
    ("Shopping", ["buy", "shop", "sell", "price", "store", "market", "purchase",
                          "customer", "discount", "wallet", "cash", "expensive", "cheap",
                          "order", "pay", "money", "cost", "expense", "budget", "bill",
                          "invoice", "refund", "exchange", "currency", "wealth", "rich",
                          "poor", "afford", "transaction", "commercial", "brand", "goods"]),
    ("Leisure & Entertainment", ["play", "game", "music", "movie", "sport", "hobby", "fun",
                                 "entertainment", "holiday", "concert", "theater", "sing",
                                 "dance", "photo", "camera", "art", "museum", "festival",
                                 "celebration", "amusement", "leisure", "recreation",
                                 "performance", "exhibition", "tourism", "relax", "entertain"]),
    ("Relationships", ["friend", "love", "relationship", "marry", "husband", "wife",
                                "romantic", "date", "engage", "divorce", "partner", "family",
                                "parent", "brother", "sister", "son", "daughter", "relative",
                                "marriage", "engagement", "roommate", "neighbor", "guest",
                                "host", "intimate", "affection", "companion"]),
    ("Home & Environment", ["home", "house", "room", "environment", "nature", "city",
                            "building", "furniture", "pollution", "climate", "weather",
                            "garden", "address", "rent", "apartment", "property", "real estate",
                            "ecology", "ecosystem", "recycle", "conservation", "landscape",
                            "urban", "rural", "housing", "residence", "facility", "construction"]),
    ("People & Personal", ["person", "people", "man", "woman", "name", "child", "mother",
                          "father", "self", "human", "gentle", "lady", "gentleman", "baby",
                          "society", "community", "citizen", "generation", "age", "gender",
                          "identity", "population", "ethnic", "minority", "majority",
                          "social", "individual", "group", "public", "crowd"]),
    ("Politics & Government", ["government", "politics", "policy", "president", "election",
                               "war", "peace", "revolution", "institution", "organization",
                               "authority", "regime", "diplomacy", "legislation", "parliament",
                               "minister", "democracy", "republic", "nation", "country",
                               "international", "foreign", "domestic", "coalition", "opposition",
                               "campaign", "referendum", "sovereignty", "treaty", "alliance"]),
    ("Law & Order", ["law", "legal", "court", "judge", "crime", "criminal", "justice",
                     "right", "rule", "regulation", "arrest", "trial", "sentence", "punish",
                     "prison", "police", "offense", "violation", "legal", "lawyer", "attorney",
                     "prosecution", "defendant", "verdict", "appeal", "constitution", "amendment"]),
    ("Science & Technology", ["science", "technology", "engineering", "research", "experiment",
                              "computer", "software", "data", "internet", "digital", "invention",
                              "innovation", "laboratory", "math", "physics", "chemistry",
                              "biology", "technical", "technique", "automation", "robot",
                              "network", "program", "device", "equipment", "instrument",
                              "analysis", "discovery", "scientific", "hi-tech", "virtual"]),
    ("Economy & Finance", ["economy", "finance", "bank", "investment", "trade", "economic",
                           "tax", "profit", "capital", "currency", "inflation", "recession",
                           "growth", "development", "investment", "investor", "stock", "bond",
                           "loan", "debt", "revenue", "income", "consumption", "production",
                           "supply", "demand", "commerce", "financial", "monetary", "fiscal"]),
    ("Arts & Culture", ["art", "culture", "literature", "poetry", "painting", "novel", "writer",
                        "artist", "creative", "tradition", "history", "heritage", "literary",
                        "calligraphy", "sculpture", "gallery", "composer", "orchestra",
                        "literature", "author", "fiction", "poem", "drama", "tragedy",
                        "comedy", "genre", "aesthetic", "cultural", "custom", "ritual"]),
    ("Emotions & Psychology", ["emotion", "feel", "happy", "sad", "angry", "fear", "psychology",
                               "mind", "thought", "mood", "anxious", "excited", "depressed",
                               "joy", "sorrow", "happiness", "sadness", "anger", "terror",
                               "emotional", "psychological", "mental", "cognitive", "perceive",
                               "conscious", "motivation", "desire", "hope", "despair",
                               "confidence", "nervous", "calm", "upset", "glad", "upset"]),
    ("Communication & Language", ["say", "speak", "word", "language", "talk", "question",
                                  "answer", "communicate", "discussion", "conversation",
                                  "statement", "report", "announce", "declare", "explain",
                                  "describe", "mention", "express", "interpret", "translate",
                                  "vocabulary", "grammar", "pronunciation", "dialect",
                                  "argument", "debate", "negotiation", "instruction"]),
    ("Time & Quantity", ["time", "number", "quantity", "amount", "percent", "measure", "size",
                         "level", "degree", "moment", "period", "season", "century", "decade",
                         "annual", "monthly", "weekly", "daily", "hour", "minute", "second",
                         "date", "calendar", "timeline", "simultaneous", "temporary",
                         "permanent", "early", "late", "recent", "ancient", "modern"]),
    ("Action & Movement", ["move", "run", "walk", "go", "come", "arrive", "leave", "enter",
                           "exit", "push", "pull", "carry", "hold", "throw", "catch", "fall",
                           "rise", "lower", "increase", "decrease", "change", "develop",
                           "improve", "progress", "advance", "retreat", "approach", "reach",
                           "follow", "lead", "guide", "support", "oppose", "compete", "win",
                           "lose", "succeed", "fail", "attempt", "achieve", "accomplish"]),
    ("Description & Quality", ["good", "bad", "large", "small", "beautiful", "ugly",
                               "important", "different", "similar", "easy", "difficult",
                               "high", "low", "long", "short", "new", "old", "young",
                               "strong", "weak", "fast", "slow", "hot", "cold", "warm",
                               "cool", "clean", "dirty", "full", "empty", "real", "true",
                               "false", "possible", "necessary", "useful", "useless",
                               "common", "rare", "special", "normal", "strange", "famous"]),
]


def derive_category(gloss):
    """Best-effort semantic category for Level 3-5 words (no official Context)."""
    g = (gloss or "").lower()
    for cat, kws in CATEGORY_RULES:
        for kw in kws:
            if kw in g:
                return cat
    return "General"


# ---------------------------------------------------------------- main
def main():
    ced = load_cedict()
    print("cedict entries:", len(ced))

    wb = openpyxl.load_workbook(XLSX, read_only=True, data_only=True)
    words = []
    char_lvl = {}
    unmatched = []
    split_fail = []
    lvl_of_char = {}

    for li, (sheet, lvl_name) in enumerate(LEVEL_SHEETS):
        ws = wb[sheet]
        rows = list(ws.iter_rows(values_only=True))
        hdr = [str(h) if h is not None else "" for h in rows[0]]
        has_ctx = any("任務領域" in h or "Context" in h for h in hdr)
        ccol = next((i for i, h in enumerate(hdr) if "任務領域" in h or "Context" in h), None) if has_ctx else None
        vcol = next((i for i, h in enumerate(hdr) if "詞彙" in h or "Vocabulary" in h), None)
        pcol = next((i for i, h in enumerate(hdr) if "拼音" in h or "Pinyin" in h), None)
        poscol = next((i for i, h in enumerate(hdr) if "詞類" in h or "Parts of Speech" in h or "POS" in h), None)
        for row in rows[1:]:
            if vcol is None or vcol >= len(row) or row[vcol] is None:
                continue
            raw = str(row[vcol]).strip()
            if not raw:
                continue
            stripped = strip_paren(raw)
            variants = [v.strip() for v in re.split(r"[/、]", stripped) if v.strip()]
            if not variants:
                continue

            py_raw = str(row[pcol]).strip() if (pcol is not None and pcol < len(row) and row[pcol]) else ""
            py = normalize_pinyin(py_raw)
            pos = str(row[poscol]).strip() if (poscol is not None and poscol < len(row) and row[poscol]) else ""
            ctx = str(row[ccol]).strip() if (ccol is not None and ccol < len(row) and row[ccol]) else ""

            def cjk(s):
                return [c for c in s if 0x4E00 <= ord(c) <= 0x9FFF or 0x3400 <= ord(c) <= 0x4DBF]

            # characters (all variants, for the level calculator)
            chars = []
            for variant in variants:
                for c in cjk(variant):
                    if c not in chars:
                        chars.append(c)
            for c in chars:
                if c not in char_lvl or li < char_lvl[c]:
                    char_lvl[c] = li

            # zhuyin: pick the word variant whose character count the official
            # pinyin actually matches (cell "布/佈置" + "bùzhì" resolves to 佈置,
            # not 布). If no variant matches, fall back to per-character readings.
            primary = variants[0]
            zy = None
            for v in variants:
                cv = cjk(v)
                if not cv:
                    continue
                zy = compute_zhuyin(py, len(cv), cv)
                if zy is not None:
                    primary = v
                    break
            if zy is None:
                split_fail.append((lvl_name, raw, py))
                zy = char_fallback_zhuyin(cjk(primary)) or ""

            # translation (chosen word first, then the other variants)
            en = ""
            ordered = [primary] + [v for v in variants if v != primary]
            for v in ordered:
                if v in ced:
                    en = clean_gloss(ced[v])
                    break
            if not en:
                for v in ordered:
                    if v in MANUAL:
                        en = MANUAL[v]
                        break
            if not en:
                unmatched.append((lvl_name, raw, py))
                en = ""

            # category
            if ctx and ctx in CONTEXT_EN:
                cat = CONTEXT_EN[ctx]
            elif ctx:
                cat = "Other"
            else:
                cat = derive_category(en)

            words.append({"w": primary, "py": py, "zy": zy, "en": en,
                          "pos": pos, "cat": cat, "lvl": li})

    wb.close()

    print("words:", len(words))
    print("char_lvl:", len(char_lvl))
    print("split_fail:", len(split_fail))
    for x in split_fail[:20]:
        print("   SPLIT-FAIL", x)
    print("unmatched translations:", len(unmatched))
    for x in unmatched[:20]:
        print("   NO-TRANS", x)

    # category distribution
    from collections import Counter
    print("categories:", dict(Counter(w["cat"] for w in words)))

    data = {"levels": LEVEL_NAMES, "words": words, "charLvl": char_lvl}
    header = (
        "/* tocfl-data.js — TOCFL 華語八千詞表 vocabulary data.\n"
        " * Generated by build_tocfl_data.py — DO NOT EDIT BY HAND.\n"
        " *\n"
        " * Words / pinyin / parts of speech / categories (Novice 1..Level 2):\n"
        " *   SC-TOP 華語八千詞表 2024-09 (official TOCFL vocabulary list).\n"
        " * English translations:\n"
        " *   CC-CEDICT — © CC BY-SA 4.0\n"
        " *   https://creativecommons.org/licenses/by-sa/4.0/\n"
        " * Zhuyin is derived from the official pinyin by build_tocfl_data.py.\n"
        " */\n"
    )
    js = header + "const TOCFL_DATA = " + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";\n"
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(js)
    print("wrote", OUT, os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    main()
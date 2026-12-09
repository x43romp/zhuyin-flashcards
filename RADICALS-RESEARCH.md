# Radicals page — research & design notes

Status: **BUILT — `radicals.html` shipped 2026-12-08** (99 curated Kangxi radicals,
flip/quiz/anki modes, meaning-family filter, cross-page nav with `index.html`).
Companion to `ROADMAP.md` for the zhuyin-flashcards project.

---

## 1. What radicals are (and why the page exists)

- A radical (部首 bùshǒu) is the component a character is indexed under in
  Chinese dictionaries. Most are **semantic components** (meaning hints: 氵→
  water, 亻→ person), some are phonetic, a few are purely positional (丶, 乙).
- Learning radicals is the fastest way to **decode unfamiliar characters**:
  recognize the radical → guess meaning category + narrow dictionary lookup.
- Standard for traditional characters: the **Kangxi Dictionary's 214 radicals**
  (compiled 1716), ordered by stroke count 1→17. Mainland simplified
  dictionaries use smaller sets (~189–201) — irrelevant for our traditional
  focus, so **use the 214 Kangxi set**.
- Kangxi within-group ordering is by first-stroke shape (dot/hook rules) —
  too fiddly to expose to students; order cards by stroke count, then number.

## 2. Scope decision (needs user input)

| Option | Coverage | Effort | Notes |
|---|---|---|---|
| A. All 214 | 100% | High | Many obscure radicals (龠, 黽, 飛…) rarely seen in modern text |
| B. Curated core ~100–120 | ~90%+ of chars in real text | Medium | Frequency-driven selection |
| C. Phased: ship core ~100, add rest incrementally | grows | Medium + | **Recommended** |

Frequency context: ~50 high-frequency radicals supply the meaning components in
the bulk of everyday characters (multiple sources agree). The top tier:
亻口木扌氵讠(言)辶艹忄(心)日月女囗土火金石田目皿疒禾米糸(糹)虫貝足走車
邑(阝)酉里王(玉)示(礻)衣(衤)食(飠)金(釒)門馬魚鳥犬(犭)牛羊肉竹雨風…

**Validation at build time:** rank radicals by real traditional-character
frequency using Unihan `kRSKangXi` + a traditional frequency list, so the core
set is data-driven rather than eyeballed.

## 3. Card data model (fields per radical)

1. `no` — Kangxi number (1–214), shown on card
2. `glyph` — radical form
3. `name` — pedagogical name + pinyin, e.g. 氵 "sān diǎn shuǐ (three-dot
   water)" — NOT always a readable word; use classroom naming convention
4. `base` — the full character it derives from, e.g. 氵←水, 扌←手, 亻←人,
   辶←辵(chuò), 艹←艸, 讠←言, 钅←金, 飠←食, 衤←衣, 礻←示, 犭←犬
5. `meaning` — English gloss ("water, liquid")
6. `examples` — **2–3 common TRADITIONAL characters** per radical, each with
   pinyin + English (this is the most important field — radicals are learned
   through the characters they compose). e.g. 氵 → 江 jiāng (river), 海 hǎi
   (sea), 漢/汉? no — TRAD: 漢? keep 海洋漢 → 海洋漢? (use 海洋漢? careful:
   汉 is simplified; traditional is 漢/漢 — use 漢 or pick 湖/漢)
7. `strokes` — radical's own stroke count
8. `lookups` — for dictionary-lookup practice: example char total strokes −
   radical strokes = "additional strokes to count"
9. `variants` — combining forms (人→亻, 水→氵, 心→忄, 手→扌, 衣→衤,
   言→訁, 金→釒, 食→飠, 辵→辶, 犬→犭, 玉→王(as jade radical), 肉→月(flesh
   moon), 足→𧾷? traditional keeps 足)
10. `tip` — confusion-buster, only where needed (see §5)

## 4. Features (mirror index.html architecture)

Same single-file pattern, same CSS design tokens, 44px touch targets, offline,
localStorage persistence, TTS via existing `speak()` (degrades silently):

- **Tabs:** 🔀 Flip grid · ❓ Quiz · 🃏 Anki (same three modes user asked for)
- **Flip grid:** radical cards → flip to name/meaning/examples; shuffle button
- **Quiz:** 4 multiple-choice directions — radical→meaning, meaning→radical,
  radical→pinyin/name, and **example-character→which-radical** (unique to
  radicals, very powerful: "which radical is in 海?")
- **Anki:** same SM-2-ish SRS as zhuyin page; **separate localStorage keys**
  (`radicals-zones-v1`, `radicals-srs-v1`) so progress never mixes
- **Filter menu ("Zones" equivalent):** radicals don't have articulation
  zones — two candidate groupings:
  - (a) **meaning families**: people/body · nature/weather · plants · animals ·
    food/drink · tools/objects · buildings/places · movement · speech/mind ·
    money/treasure · enclosures … (recommended — mirrors the zhuyin-zone UX)
  - (b) stroke-count groups (1-stroke … 17-stroke) — dictionary-like, less
    pedagogically useful but good as a secondary sort
- **Radical-specific extra (optional, later):** "Build a character" view —
  show the example character with its radical highlighted, tying parts→whole
- **Cross-links (user's explicit request):** top-right nav on BOTH pages —
  `index.html` gets "Zhuyin · Radicals" links; `radicals.html` gets
  "Radicals · Zhuyin". Nav lives in the header row, right side.

## 5. Content gotchas (must encode in card tips)

- **阝 is two radicals:** left = 阜 fù **#170** (mound/hill: 陽院除陵) "left ear";
  right = 邑 yì **#163** (city/place: 都郡鄉鄰) "right ear". Same shape, different
  families — classic learner confusion. (Numbers verified against Unihan
  `kRSUnicode`: 陽/院/際/除/陵 → 170.x; 都/鄉/郡/郊 → 163.x. Note 169 = 門, not 阝.)
- **月 = two things:** flesh/meat (肌肺肝腿 — "肉月旁") vs moon/time (明期朗).
- **王 = king or jade:** as left-side radical it's usually 玉 jade (珠現理玩).
- **礻 vs 衤:** 礻 = 示 spirit/rites (禮福神) vs 衤 = 衣 clothing (褲被襖).
- **广 vs 疒:** 广 yǎn = building/shelter (店府床) vs 疒 = illness (病疼痛).
- **灬 = fire variant** (熱煮熬蒸) "four-dot fire", not water.
- **辶 = 辵 chuò** (walk/move: 道遠邊這) — 3 strokes as written.
- **艹 = 艸 grass**, **讠/訁 = 言 speech**, **钅/釒 = 金 metal/money**,
  **飠 = 食 eat**, **糹/糸 = silk/thread**, **犭 = 犬 dog** — all show the
  simplified↔traditional mapping on the card for heritage learners.
- Stroke counts as written (traditional forms): 阝 = 3 strokes in traditional
  counting (2 in simplified) — dictionary conventions differ; note it.
- Some radicals are not standalone characters (氵扌艹辶…) — name them by
  classroom convention, not by pronunciation.

## 6. Data sources for the build (all offline-embeddable)

- **Kangxi 214 list** (glyph, number, strokes, meaning): Unicode Kangxi
  Radicals block U+2F00–U+2FDF gives glyphs for free (no assets needed);
  public-domain radical tables (e.g. archchinese.com, Unicode's
  KangxiRadicals property file) provide numbers/strokes/meanings.
- **Unihan.zip** (Unicode, public domain): `kRSKangXi` = "radical.number" per
  character, `kTotalStrokes`, `kMandarin` (pinyin), `kDefinition`,
  `kCantonese` → auto-generate/validate example characters with correct
  pinyin + gloss + stroke math.
- **Traditional frequency list** (e.g. Academia Sinica / published top-3000
  lists) → rank which characters make good examples, and which radicals
  deserve the core set.
- **Stroke-order SVGs** (hanziwriter / Make Me a Hanzi — free, covers
  traditional): only needed if we later add a tracing mode; embed as data,
  no runtime dependency. Deferred unless requested.
- Everything gets **embedded in radicals.html** — no external fetches, same
  zero-dependency rule as index.html.

## 7. Build plan sketch (when user gives go-ahead)

1. Generate radical dataset (script: Kangxi table + Unihan + frequency rank)
   → curated JSON → embedded in page.
2. Scaffold radicals.html by adapting index.html's shell/tabs/CSS tokens.
3. Wire the three modes (flip/quiz/anki) + meaning-family filter menu.
4. Add top-right nav links to BOTH pages.
5. Browser-verify (desktop + mobile), clean-state smoke test, README update.

## 8. Open questions for the user

1. **Scope:** all 214, curated core ~100, or phased (recommended)?
2. **Filter grouping:** meaning families (recommended) or stroke counts?
3. **Examples per card:** 2 or 3 traditional characters?
4. **Quiz directions:** which of the four to include (or all)?
5. **Filename/labels:** `radicals.html`, nav labels "Zhuyin" / "Radicals"?
6. Any extra modes wanted later (stroke tracing, build-a-character)?

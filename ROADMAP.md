# 注音符號 · Zhuyin Flashcards — Roadmap

> **For autonomous coding agents.** Written 2026-12-08 so each task can be executed
> without any conversational context. Everything you need is in this document and
> the repository. If a task's spec conflicts with what you find in the code, **trust
> the code**, adapt, and note the deviation in your final report.

---

## 0. Read this first

### The project
- Repo root: `/Users/romp/Projects/zhuyin-flashcards/`
- The entire app is **one file: `index.html`** (~1,127 lines, ~46 KB) with embedded
  CSS and JS. Plus `README.md`.
- **Hard rules — do not break these:**
  1. Keep it a single self-contained file. **No frameworks, no build step, no
     external network requests.** The app works offline and is hosted on GitHub Pages.
  2. Do **not rename** existing DOM ids, CSS classes, or `localStorage` keys —
     later tasks and the user depend on them.
  3. Preserve the visual design language: reuse the existing CSS custom properties
     in `:root` (`--paper`, `--card`, `--ink`, `--muted`, `--line`, `--accent`,
     `--teal`, `--gold`, `--green`, `--yellow`, `--red-soft`, `--radius`, `--shadow`).
     Never introduce a new palette. Warm cream/paper aesthetic.
  4. Touch targets ≥ 44 px (`min-height: 44px`) — mobile-friendly.
  5. Traditional-Chinese font stack stays: `-apple-system, BlinkMacSystemFont,
     "Segoe UI", "PingFang TC", "Heiti TC", "Microsoft JhengHei",
     "Noto Sans TC", sans-serif`.
- **Existing storage keys (do not rename, do not wipe casually):**
  - flip-mode learned marks (loaded near top of script; grep `LEARN` to find it)
  - `zhuyin-zones-v1` — enabled zone ids (built via `String.fromCharCode(...)`
    into constant `ZONE_STORE`; see note below)
  - `zhuyin-srs-v1` — Anki schedule (constant `ANKI_STORE`)
- **Tooling quirk:** some editing environments redact string literals that look
  like secrets/keys (this already happened to the zone key in this repo — it was
  rebuilt as `String.fromCharCode(122,104,...)` into `ZONE_STORE`). If your
  editor mangles such literals, build them from char codes the same way and
  **verify the bytes on disk after writing**.

### Execution order
Run tasks **strictly in order: T0 (optional) → T1 → T2 → T3 → T4 → T5.**
Every task edits the same `index.html`, so parallel execution will conflict.
Each task is independently shippable and verified before the next one starts.

### Definition of done (every task)
1. All acceptance criteria below met.
2. `node --check` equivalent passes:
   `node -e "const m=require('fs').readFileSync('index.html','utf8').match(/<script>([\s\S]*)<\/script>/); new Function(m[1]); console.log('JS OK')"`
   (node is at `/Users/romp/.nvm/versions/node/v24.22.1/bin/node` or on PATH)
3. Verified in a real browser: open
   `file:///Users/romp/Projects/zhuyin-flashcards/index.html?cb=N` (increment N
   each time to defeat caching), exercise the acceptance criteria, and capture
   evidence (probe output or screenshots). Check the console for errors.
4. `README.md` updated if user-visible behavior changed.
5. Committed (if T0 was done): message format `T1: <short title>`.

### Browser-verification pitfalls (learned the hard way in this repo)
- A tab can drift to `about:blank` and every `getElementById` returns null —
  re-navigate before probing.
- `location.reload()` has produced `SecurityError` on `localStorage` in this
  harness — navigate to the fresh URL instead.
- Screenshots capture the viewport only — scroll before capturing buttons
  that sit below the fold.
- Probing `textContent` concatenates across `<br>` tags — that is a harness
  artifact, not an app bug.

---

## Baseline (as of 2026-12-08)

- **37 symbols** in `DECK` (lines ~495–535). Record shape:
  `{ bopo, py, cat, ex, expy, mean, hint }` where `cat` ∈ `initial|final|medial`
  (21 initials + 13 finals + 3 medials), `ex` is a single example character,
  `expy` is its pinyin **with tone marks**.
- **Three tabs/modes**: `#tab-flip`/`#view-flip` (flip cards), `#tab-quiz`/
  `#view-quiz` (multiple choice), `#tab-anki`/`#view-anki` (spaced repetition).
  `setMode(name)` (~line 1109) loops `["flip","quiz","anki"]`, toggles
  `aria-selected` on `#tab-<m>` and `hidden` on `#view-<m>`, then calls
  `startQuiz()` / `startAnki()` as appropriate. Tab click listeners follow (~line 1118).
- **11 zones** (`ZONES`): labials ㄅㄆㄇㄈ · alveolars ㄉㄊㄋㄌ · velars ㄍㄎㄏ ·
  palatals ㄐㄑㄒ · retroflex ㄓㄔㄕㄖ · sibilants ㄗㄘㄙ · vowels ㄚㄛㄜㄝ ·
  diphthongs ㄞㄟㄠㄡ · nasals ㄢㄣㄤㄥ · rhotic ㄦ · medials ㄧㄨㄩ.
  Zone buttons: `#zones-btn-flip`, `#zones-btn-quiz`, `#zones-btn-anki`
  (class `zone-btn`, badge span `.zcount`), popup `#zone-pop`, helpers
  `buildZonePop()`, `updateZoneButtons()`, `activeIndices()`, `closeZoneMenu()`.
- **Anki internals**: constant `ANKI_STORE` (`"zhuyin-srs-v1"`, built from char
  codes), `srs` object, `saveSrs()`, `startAnki()`, `ankiCardState(i)`. Markup
  `#view-anki` (~lines 433–476): stats bar `.quiz-top` with `#anki-due`,
  `#anki-left`, `#anki-reviewed`; card `#anki-card`; grading buttons
  `#anki-again`/`#anki-okay`/`#anki-easy`; done screen `#anki-done` with
  `#anki-again-btn` ("Start a new session"). Swipe: left=Again, right=Easy.
  Keyboard guard pattern used by existing keydown handlers:
  `if ($("view-<mode>").classList.contains("hidden")) return;` plus
  `if (e.target.closest("input, textarea, button")) return;` (Anki handler, ~line 1080).
- **Quiz feedback**: `#feedback` panel (CSS ~line 299: `.feedback` with
  `border-left: 5px solid var(--accent)`), verdict `#fb-verdict` gets class
  `good`/`bad` (JS ~line 872), detail `#fb-detail`. JS adds `show` class at ~line 877.
- **TTS**: existing `speak()` helper (grep `speechSynthesis`) with a zhuyin/
  Chinese voice detection; must degrade silently when no Chinese voice exists.
- **Flip mode**: `#grid` of `.slot` cards, `flipOrder` shuffle array,
  `#reset-learned` button (class `ghost-btn`, line ~384) — the pattern T1 copies.

---

## T0 — Version control baseline (optional, 10 min)

The project is **not a git repo yet**. Recommended before any agent work so every
task is revertible.

1. `cd /Users/romp/Projects/zhuyin-flashcards && git init`
2. `.gitignore`: `node_modules/`, `.DS_Store`
3. `git add -A && git commit -m "Baseline: flip + quiz + anki modes"`
4. Record the commit hash in your report. If a GitHub remote is desired, ask the
   user first (do not create one unilaterally).

Skip only if the user says no.

---

## T1 — Anki mode: "Reset schedule" button (small)

**Why:** Once a card is graded, its next review can be days away
(`iv` grows 1 day → several days). The user wants a way to wipe the schedule so
**all cards are due immediately** and they can run through everything again
without waiting. Today `#anki-again-btn` only restarts the session queue (it does
not clear the schedule) and `#reset-learned` only clears flip-mode marks.

**Where:**
- Markup: `#view-anki` stats bar `.quiz-top` (~lines 435–442, next to
  `#zones-btn-anki`).
- JS: near the existing Anki button listeners (~lines 1074–1077) and the
  `#reset-learned` handler (grep `reset-learned`) for the confirm pattern.

**Spec:**
1. Add a button mirroring `#reset-learned`'s style:
   ```html
   <button class="ghost-btn" id="anki-reset" title="Clear the review schedule">↺ Reset</button>
   ```
   Place it inside `.quiz-top` (the stats bar is always visible in Anki mode, so
   the button is reachable even from the done screen).
2. Handler:
   - Ask for confirmation first (match the existing `#reset-learned` pattern,
     e.g. `confirm("Clear your review schedule? All 37 cards will be due immediately.")`
     — adapt wording; if that handler doesn't confirm, add one here anyway).
   - On confirm: clear the SRS store. Inspect how `srs` is declared (if `const`,
     clear in place: `for (const k in srs) delete srs[k];` then `saveSrs();`;
     if `let`, reassign `{}` and `saveSrs()`). Alternatively remove the
     `ANKI_STORE` item from `localStorage` **and** clear the in-memory `srs` —
     either is fine as long as both are consistent.
   - Call `startAnki()` to rebuild the queue from all active cards. Verify
     `startAnki()` also hides `#anki-done` and re-shows `#anki-play` (the
     `#anki-again-btn` on the done screen relies on it, so it should); if not,
     fix that as part of this task.
3. Do **not** touch flip-mode learned marks, zone selections, or the session
   counters' display logic beyond what `startAnki()` already does.

**Acceptance criteria / verification:**
- [ ] Grade a few cards Easy (schedule now has future-due entries: check
      `localStorage["zhuyin-srs-v1"]` is non-empty and Anki stats show Due < 37).
- [ ] Click Reset → confirm dialog appears → confirm → Due returns to the number
      of active zone cards, the SRS store is empty (`{}` or key removed), and the
      queue restarts with all cards.
- [ ] Cancel on the confirm dialog changes nothing.
- [ ] Reset works while the done screen (`#anki-done`) is showing.
- [ ] With all zones off, Reset shows the existing "No zones all off" empty note.
- [ ] Other modes unaffected; no console errors.
- [ ] README: document the Reset button under Anki mode.

---

## T2 — Quiz: correct answers must not show a red border (small)

**Why:** The feedback panel after answering has a hard-coded red left border
(`border-left: 5px solid var(--accent)`, `#bf3b2b`) regardless of right/wrong.
Red reads as "wrong", which confuses users when their answer was correct. The
verdict *text* already turns green (`#fb-verdict.good`), only the border is wrong.

**Where:**
- CSS: `.feedback` rule (~line 299–303).
- JS: answer-reveal code (~lines 869–877), specifically `fb.classList.add("show")`
  at ~line 877.

**Spec:**
1. CSS — add two modifier rules right after the `.feedback.show` rule:
   ```css
   .feedback.good { border-left-color: var(--green); }
   .feedback.bad  { border-left-color: var(--accent); }
   ```
2. JS — set both the state class and the show class in one place so classes
   never accumulate or go stale between questions. Replace
   `fb.classList.add("show");` with a full assignment:
   ```js
   fb.className = "feedback show " + (correct ? "good" : "bad");
   ```
   Then grep for where `show` is removed from `#feedback` (between questions /
   on `startQuiz`) and make sure it still hides the panel (with the className
   assignment above, leftover `good`/`bad` classes on a hidden panel are
   harmless, but verify).
3. Leave `.verdict.good`/`.verdict.bad` text colors and the `.opt.correct`/
   `.opt.wrong` option colors exactly as they are — they already work.

**Acceptance criteria / verification:**
- [ ] Answer correctly → feedback panel's left border is **green**; verdict text
      still green. Answer incorrectly → border stays red.
- [ ] Border color is correct on the *next* question too (no stale class).
- [ ] Flip/Anki modes unaffected. No console errors.
- [ ] Screenshot evidence of both states (correct + incorrect).

---

## T3 — Keyboard mode: core typing game (large)

**Why (user's words):** *"Create a keyboard learning game. Use the layout of the
Apple Zhuyin keyboard (for example, 1 is b, q is p, a is m, z is f). Show them a
word and how to type it in zhuyin. When the user presses 1, it'll automatically
replace it with ㄅ. Assume the user does not have a zhuyin keyboard, but a regular
QWERTY keyboard with zhuyin character stickers on them."*

Goal: the learner looks at a Chinese word, sees its zhuyin, and types it on a
sticker-covered QWERTY keyboard. Each physical key press inserts the matching
zhuyin symbol on screen (1 → ㄅ appears).

### T3.1 — The authoritative key layout (Dachen / 大千, Apple's Zhuyin layout)

**AUTHORITATIVE — provided and confirmed by the user on 2026-12-08.** This is
the table to use verbatim; it matches the two web sources checked earlier and
the user's anchor examples (1=ㄅ, q=ㄆ, a=ㄇ, z=ㄈ ✓). Do not re-derive it.
Notation notes for the implementer:

- Letters are shown as printed on keycaps (Apple's diagram uses uppercase).
  Physical key events arrive lowercase — store `KBD_MAP` keys in lowercase and
  lowercase the input before matching.
- The ㄦ key is the minus key: `−` on Apple's diagram, but a US keyboard
  reports `-` (U+002D). Map `-` (optionally also `−`).

**Row 1 — number row**

| Key | Zhuyin | | Key | Zhuyin | | Key | Zhuyin |
|-----|--------|-|-----|--------|-|-----|--------|
| `1` | ㄅ | | `5` | ㄓ | | `9` | ㄞ |
| `2` | ㄉ | | `6` | ˊ | | `0` | ㄢ |
| `3` | ˇ | | `7` | ˙ | | `−` | ㄦ |
| `4` | ˋ | | `8` | ㄚ | | | |

**Row 2 — QWERTY top**

| Key | Zhuyin | | Key | Zhuyin | | Key | Zhuyin |
|-----|--------|-|-----|--------|-|-----|--------|
| `Q` | ㄆ | | `U` | ㄧ | | | |
| `W` | ㄊ | | `I` | ㄛ | | | |
| `E` | ㄍ | | `O` | ㄟ | | | |
| `R` | ㄐ | | `P` | ㄣ | | | |
| `T` | ㄔ | | | | | | |
| `Y` | ㄗ | | | | | | |

**Row 3 — home row**

| Key | Zhuyin | | Key | Zhuyin | | Key | Zhuyin |
|-----|--------|-|-----|--------|-|-----|--------|
| `A` | ㄇ | | `J` | ㄨ | | | |
| `S` | ㄋ | | `K` | ㄜ | | | |
| `D` | ㄎ | | `L` | ㄠ | | | |
| `F` | ㄑ | | `;` | ㄤ | | | |
| `G` | ㄕ | | | | | | |
| `H` | ㄘ | | | | | | |

**Row 4 — bottom row**

| Key | Zhuyin | | Key | Zhuyin | | Key | Zhuyin |
|-----|--------|-|-----|--------|-|-----|--------|
| `Z` | ㄈ | | `M` | ㄩ | | | |
| `X` | ㄌ | | `,` | ㄝ | | | |
| `C` | ㄏ | | `.` | ㄡ | | | |
| `V` | ㄒ | | `/` | ㄥ | | | |
| `B` | ㄖ | | | | | | |
| `N` | ㄙ | | | | | | |

Tone keys:  Space = 1st tone (no mark)   6 = ˊ (2nd)   3 = ˇ (3rd)   4 = ˋ (4th)   7 = ˙ (neutral)

All 37 symbols are covered exactly once (verified programmatically: no
duplicates, none missing). Tone-mark characters for display:
`ˊ` U+02CA, `ˇ` U+02C7, `ˋ` U+02CB, `˙` U+02D9 (spacing modifier letters —
**not** combining diacritics).

### T3.2 — Data: target zhuyin per deck card

Add a **`zy` field** to each `DECK` entry: the target word's zhuyin **symbols
only** (no tone marks — tone comes from `expy`, see T3.3). Reference values
(derived with standard pinyin→zhuyin rules; **verify each by reading it back
against the chart**, fix and report any that disagree):

| bopo | ex | expy | zy | | bopo | ex | expy | zy |
|------|----|------|----|-|------|----|------|----|
| ㄅ | 八 | bā | ㄅㄚ | | ㄢ | 山 | shān | ㄕㄢ |
| ㄆ | 爬 | pá | ㄆㄚ | | ㄣ | 门 | mén | ㄇㄣ |
| ㄇ | 妈 | mā | ㄇㄚ | | ㄤ | 忙 | máng | ㄇㄤ |
| ㄈ | 飞 | fēi | ㄈㄟ | | ㄥ | 灯 | dēng | ㄉㄥ |
| ㄉ | 大 | dà | ㄉㄚ | | ㄦ | 儿 | ér | ㄦ |
| ㄊ | 他 | tā | ㄊㄚ | | ㄧ | 一 | yī | ㄧ |
| ㄋ | 你 | nǐ | ㄋㄧ | | ㄨ | 五 | wǔ | ㄨ |
| ㄌ | 来 | lái | ㄌㄞ | | ㄩ | 鱼 | yú | ㄩ |
| ㄍ | 狗 | gǒu | ㄍㄡ | | ㄚ | 啊 | a | ㄚ ⚠ |
| ㄎ | 看 | kàn | ㄎㄢ | | ㄛ | 哦 | ò | ㄛ |
| ㄏ | 好 | hǎo | ㄏㄠ | | ㄜ | 鹅 | é | ㄜ |
| ㄐ | 鸡 | jī | ㄐㄧ | | ㄝ | 耶 | yē | ㄝ |
| ㄑ | 七 | qī | ㄑㄧ | | ㄞ | 爱 | ài | ㄞ |
| ㄒ | 西 | xī | ㄒㄧ | | ㄟ | 杯 | bēi | ㄅㄟ |
| ㄓ | 中 | zhōng | ㄓㄨㄥ | | ㄠ | 包 | bāo | ㄅㄠ |
| ㄔ | 吃 | chī | ㄔ | | ㄡ | 楼 | lóu | ㄌㄡ |
| ㄕ | 书 | shū | ㄕㄨ | | ㄗ | 字 | zì | ㄗ |
| ㄖ | 日 | rì | ㄖ | | ㄘ | 错 | cuò | ㄘㄨㄛ |
| ㄙ | 四 | sì | ㄙ | | | | | |

⚠ ㄚ/啊: `expy:"a"` has **no tone mark** — the only unmarked entry in the deck.
Rule T3.3 makes it neutral tone. Flag this in your report; it is a one-line
change if the user prefers 1st tone.

### T3.3 — Tone derivation (data convention)

- `toneFromPinyin(py)`: scan `py` for a toned vowel (ā á ǎ à ē é ě è ī í ǐ ì
  ō ó ǒ ò ū ú ǔ ù ǖ ǘ ǚ ǜ ń ň ǹ) → return 1–4. **No toned vowel → return 0
  (neutral tone).**
- **Data convention (applies to T4 too): pinyin stored in the app always carries
  explicit tone marks for tones 1–4; an unmarked syllable means neutral tone.**
- Expected input sequence for a card = its `zy` symbols, followed by one tone
  element whose expected key is:
  `{ 1: " " (Space), 2: "6", 3: "3", 4: "4", 0: "7" }`.
- Audit: run the parser over all 37 `expy` values at implementation time; the
  only expected neutral-tone result is 啊/a. Report anything else.

### T3.4 — UI spec

1. **Fourth tab**: `<button class="tab" id="tab-kbd" role="tab"
   aria-selected="false">⌨️ 鍵盤 Keyboard</button>` after `#tab-anki`.
   New section `#view-kbd` (class `hidden`, same role/tabindex pattern as the
   others). Extend `setMode()` (~line 1109): add `"kbd"` to the mode loop and
   `if (mode === "kbd") startKbd();`; add the tab click listener next to the
   existing three (~line 1118).
2. **Stats bar** (reuse `.quiz-top`/`.stats` pattern): `Word n/N` ·
   `Score` · `Streak`, plus a fourth zone button `#zones-btn-kbd`
   (class `zone-btn` + `.zcount` badge) so keyboard mode respects zone filters
   like the others. Read `updateZoneButtons()` (~line 585) and extend whatever
   list/class it iterates to include `#zones-btn-kbd`; verify the zone popup
   (`#zone-pop`, `zoneOpenFor`/`buildZonePop()`) anchors correctly on it.
3. **Target area**: the example word big (e.g. 中), its pinyin with tones
   (`zhōng`), and the ghost target line showing the full zhuyin to type
   (`ㄓㄨㄥ`) with typed-so-far characters revealed and the next expected
   element shown faintly. Highlight the card's own `bopo` symbol inside the
   ghost line (the symbol being learned) — subtle color, e.g. `--teal`.
   A small badge shows the current expected tone when relevant
   (e.g. "ˊ 2nd tone — press 6").
4. **On-screen keyboard**: four rows of keycaps rendered from a `KBD_MAP`
   constant (the table from T3.1, as data: rows of `[key, symbol]` pairs plus
   tone keys and a space bar). Each keycap shows the Latin letter (main glyph,
   like a real key) and the zhuyin sticker symbol (small, corner or below —
   styled like a sticker: slightly rotated is fine, but keep it legible).
   Tone keys 3/4/6/7 show their mark; the space bar is labeled for 1st tone.
   Unmapped QWERTY keys (`= [ ] ' \`) may be shown dimmed or omitted — omitting
   is fine. Keycaps are `<button>`s with `aria-label="key 1, ㄅ"`; clicking one
   counts as that keypress (touch support). **Blur the keycap after activation**
   so a focused keycap doesn't double-fire on physical Space/Enter.
5. **The expected key pulses/highlights** (green ring or background tint) so the
   learner can see where to press. Use existing tokens (`--green`,
   `--green-soft`) or a CSS animation.
6. **Input line**: typed zhuyin appears here as the user types (1 → ㄅ).
   Wrong press → keycap flashes red (`--accent`/`--red-soft`), brief shake
   animation on the input line, error counted for the word, streak reset —
   but the word is **not** advanced; the learner retries.
7. **Feedback on completion**: word complete → brief success state,
   `speak()` the example word (reuse existing TTS helper; must degrade silently
   without a Chinese voice), score++, streak++, auto-advance after ~900 ms.
8. **Session**: play all cards from active zones in shuffled order (reuse
   `activeIndices()` + `shuffle()`). End → summary screen (reuse `.summary`
   pattern): words typed, score, best streak, total errors, "↻ Play again".
9. **Keyboard handling**: add a keydown listener near the existing ones
   (~lines 1080–1106). Guards, in order:
   - `if ($("view-kbd").classList.contains("hidden")) return;`
   - `if (!$("zone-pop").classList.contains("hidden")) return;` (popup open)
   - `if (e.target.closest && e.target.closest("input, textarea")) return;`
   - For `" "` (Space) and `Enter`: `e.preventDefault()` when the active
     element is a keycap button (prevents double-input), then process normally.
   - Ignore modifier combos (Ctrl/Cmd/Alt held).
   - Normalize: letters lowercased; punctuation compared as-is
     (`- , . / ;`); `" "` for Space.
   - Keys that are in neither `KBD_MAP` nor the tone set count as a wrong press.
10. **`startKbd()`**: builds the word queue from `activeIndices()` (respecting
    zones), resets session stats, renders the first word. Empty-zones case shows
    the same `.empty-note` pattern as Anki.

### T3.5 — Acceptance criteria / verification

- [ ] Fourth tab appears, switches cleanly; `aria-selected` correct on all four
      tabs after switching; the other three modes still work unchanged.
- [ ] Programmatic assert: every one of the 37 symbols appears exactly once in
      `KBD_MAP`, and the 5 tone inputs (Space/3/4/6/7) map as specified.
- [ ] Type 中's target ㄓㄨㄥ via physical key events (or dispatched
      KeyboardEvents): ㄓ appears after pressing `5`, etc. After the last symbol,
      the expected element is the tone (ō → 1st tone → Space). Wrong key flashes
      red and does not advance.
- [ ] Tone keys work for all tones: test one card per tone (e.g. 妈 mā →
      Space, 狗 gǒu → 3, 鹅 é → 6, 大 dà → 4, 啊 a → 7).
- [ ] On-screen keycaps: clicking the expected keycap advances identically;
      clicking a wrong one flashes red; the expected keycap is visually
      highlighted at every step.
- [ ] Zone filtering: turn off a zone → those words never appear; `#zones-btn-kbd`
      badge updates like the other three buttons.
- [ ] Session summary renders; "Play again" restarts; TTS speaks the word when a
      Chinese voice exists and fails silently when it doesn't.
- [ ] Cross-mode key safety: with Quiz visible, pressing `1`–`4` answers the
      quiz and does nothing in keyboard mode, and vice versa.
- [ ] No console errors; `node --check` equivalent passes; works at 375 px width
      (on-screen keyboard may scroll horizontally inside its container — must
      not break page layout).
- [ ] README: add a "Keyboard mode" feature bullet + shortcuts.

---

## T4 — Keyboard mode: multi-syllable words + polish (medium)

**Why:** T3 drills single-syllable words (one symbol sequence + tone). Real
typing practice needs multi-syllable words, plus a reference chart the learner
can keep open while memorizing sticker positions.

### T4.1 — Word data

Add a `KEYWORDS` array (next to `ZONES`/`DECK`), entries
`{ h, p, z }` where `h` = display word, `p` = pinyin **space-separated with
explicit tone marks** (unmarked syllable = neutral tone, per T3.3 convention),
`z` = zhuyin symbols **space-separated per syllable, no tone marks** (e.g.
`{ h: "你好", p: "nǐ hǎo", z: "ㄋㄧ ㄏㄠ" }`). Seed list below — **verify every
`z` by reading it back against the T3.1 chart and `p` against standard pinyin;
fix and report any errors**:

| h | p | z (reference — verify) |
|---|---|---|
| 你好 | nǐ hǎo | ㄋㄧ ㄏㄠ |
| 谢谢 | xiè xie | ㄒㄧㄝ ㄒㄧ (2nd syllable neutral) |
| 再见 | zài jiàn | ㄗㄞ ㄐㄧㄢ |
| 老师 | lǎo shī | ㄌㄠ ㄕ |
| 学生 | xué sheng | ㄒㄩㄝ ㄕㄥ (2nd neutral) |
| 朋友 | péng yǒu | ㄆㄥ ㄧㄡ |
| 电话 | diàn huà | ㄉㄧㄢ ㄏㄨㄚ |
| 中国 | zhōng guó | ㄓㄨㄥ ㄍㄨㄛ |
| 学习 | xué xí | ㄒㄩㄝ ㄒㄧ |
| 早安 | zǎo ān | ㄗㄠ ㄢ |

Expand to **at least 16 words**, covering every final (ㄚ ㄛ ㄜ ㄝ ㄞ ㄟ ㄠ ㄡ
ㄢ ㄣ ㄤ ㄥ ㄦ), the ü medial (ㄩ, e.g. via xué/qù/jū), retroflex initials
(ㄓㄔㄕㄖ), and at least two neutral-tone syllables. Keep words common and
friendly to stickers. (Seeds use simplified characters to match the deck's
`ex` values; if the user prefers traditional, swap `h` only — `z`/`p` unchanged.)

### T4.2 — Gameplay

1. **Round-type toggle** in `#view-kbd` (pattern: `#dir-toggle` in quiz):
   「字 Syllables」 / 「詞 Words」. Default: Syllables (T3 behavior).
2. **Words mode**: flatten each keyword's `z` symbols and `p` tones into one
   input sequence: per syllable → its symbols, then its tone element
   (1→Space, 2→6, 3→3, 4→4, 0→7). Ghost line shows syllables separated by
   spaces; typed symbols fill in left-to-right across syllables. The tone badge
   shows the current syllable's expected tone. Word complete → success +
   `speak(h)` + advance.
3. **Zones**: Words mode plays all keywords regardless of zones (words are not
   zone-tagged); Syllables mode keeps T3's zone filtering. State this in the UI
   copy if cheap (e.g. a hint line), otherwise in README.
4. **Chart overlay**: a 「📖 Chart」 ghost button toggles a full-screen (or
   panel) overlay rendering the complete T3.1 keyboard with all 37 symbols +
   tone keys — the sticker reference sheet. Close on button/Escape/click-outside.
   Reuse `--card`/`--shadow` tokens; must not scroll-jack the page.
5. **Stats**: track best streak across sessions in `localStorage` under a new
   key (name it yourself, e.g. built via `String.fromCharCode` if your tooling
   redacts literals — **verify on disk**). Show "Best" in the keyboard stats bar.

### T4.3 — Acceptance criteria / verification

- [ ] Toggle switches round type; both rounds playable end-to-end.
- [ ] Type 你好 fully: ㄋㄧ + tone 3 (`3` key) + ㄏㄠ + tone 3 → success, TTS,
      advance. Type 谢谢 including the neutral-tone second syllable (`7` key).
- [ ] Every `KEYWORDS` entry round-trips: `z` reads back to `p` through the
      chart (write a throwaway dev script or verify by hand; include the table
      of verified words in your report).
- [ ] Chart overlay opens/closes, doesn't break layout, Escape closes it.
- [ ] Best streak persists across reload; resets only via… nothing — it's a best.
- [ ] T3 acceptance criteria still pass (regression).
- [ ] No console errors; 375 px width OK; README updated (Words mode, chart,
      storage key note).

---

## T5 — Release QA + docs (small)

Final sweep before the user ships it.

- [ ] **All four modes regression-tested in one browser session**: flip
      (flip/learned/shuffle/zones), quiz (answer/feedback colors/direction
      toggle/summary), Anki (reveal/all three grade buttons **including Okay —
      it has never been clicked in testing**/swipe persistence/reset from T1),
      keyboard (both rounds, chart overlay).
- [ ] Persistence: reload mid-quiz, mid-Anki-session, mid-keyboard-session —
      state behaves sanely; learned marks, zones, SRS, best streak all survive.
- [ ] Narrow viewport (375×667): no horizontal page overflow anywhere; every
      interactive element ≥ 44 px tap target.
- [ ] Console clean in all modes; `node --check` equivalent passes.
- [ ] README accuracy pass: features list, keyboard shortcuts for every mode,
      storage keys, GitHub Pages deploy steps still correct.
- [ ] Footer claim "Works offline · progress saved in your browser" still true —
      no external requests introduced by T1–T4 (grep for `http://`, `https://`,
      `fetch(`, `<link`, `<script src`).
- [ ] Final commit; report a summary of everything changed, verification
      evidence, and any spec deviations.

---

## Decision log (user: veto anything here)

1. **Keyboard game = fourth tab** (after Anki), labeled 鍵盤 Keyboard.
2. **Layout = Dachen (大千)**, Apple's Zhuyin layout — **user-provided and
   confirmed 2026-12-08** (the T3.1 table is authoritative; matches two web
   sources + the user's anchor examples). Do not re-derive.
3. **Game shows the target zhuyin as a guide** (ghost line) — this is a sticker-
   position learning aid, not a recall test. (If the user later wants a
   hide-the-answer recall mode, that's a new task.)
4. **Tone entry via the layout's tone keys** (Space/3/4/6/7) — forced by the
   real Apple layout; tones are part of typing zhuyin.
5. **Split into T3 (syllables, existing deck data) → T4 (multi-syllable words,
   new curated list)** so each task is independently shippable and the risky new
   data lands last with verification.
6. **Unmarked pinyin = neutral tone** (data convention). Only 啊/a is affected
   today → neutral (key 7). One-line change if the user disagrees.
7. **Anki reset = full schedule wipe** with confirm (user asked to "run through
   all of the cards again without waiting another day"). No lighter "pull due
   dates forward" variant for now.
8. **Quiz fix = green/red feedback border** only; option-button and verdict-text
   colors already correct.
9. **T0 git baseline included as optional** — user previously didn't answer the
   `git init` offer; agents must not create a remote unilaterally.

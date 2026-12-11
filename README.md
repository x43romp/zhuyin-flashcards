# 注音符號 · Zhuyin Flashcards + 部首 · Radicals Flashcards + TOCFL 詞彙 + Lessons

Four single-file web apps for learning Traditional Chinese, side by side:

- **`index.html`** — the 37 Zhuyin (Bopomofo) phonetic symbols.
- **`radicals.html`** — 99 core radicals of the 214 Kangxi set.
- **`tocfl.html`** — the official TOCFL 華語八千詞表 vocabulary (7,517 words).
- **`lessons.html`** — the L01 · Zhuyin Foundations lesson player, generated
  from the personal Obsidian study vault (see below).

No build step, no dependencies — each page is one HTML file (the Zhuyin page
additionally loads its expandable dictionary, `zhuyin-dict.js`; the TOCFL page
loads its word data, `tocfl-data.js`), and a nav bar in the top-right of each
page links to the other two.

## Features

- **Cards mode** — browse all 37 symbols in a card grid; tap a card to open a
  detail popup with the pinyin, an example word with tone marks, an English
  meaning, and a pronunciation hint — easy to read, no flipping. Cards you open
  are marked *learned* (saved in your browser via `localStorage`). A **🔀 Shuffle**
  button scrambles the card order (your *learned* marks stay attached to the
  right symbols). The detail popup also shows a mini QWERTY keyboard under the
  **🔊 Hear it** button: the key that types the symbol is highlighted in red and
  the rest of its zone is tinted teal, so you can see where the symbol lives on
  the physical keyboard.
- **🔊 Auto-hear** — a **🔊 Auto** toggle in Cards, Quiz, and Anki: when it's
  on, the app speaks for you — the example word when you open a card, right
  after you pick a quiz answer, and when you reveal an Anki card. Works in
  Safari and Chromium-based browsers; on Firefox-based browsers the 🔊 buttons
  are hidden automatically (see Notes).
- **Anki mode** — spaced-repetition review. The card shows the symbol first;
  tap it (or press `Space`/`Enter`) to reveal the answer, then grade yourself
  with **Again** (red), **Okay** (yellow), or **Easy** (green) — or swipe
  left/right, or use `←`/`↑`/`→`. Cards you miss come back within the session;
  intervals grow Anki-style (1 day → several days) and your whole schedule is
  saved in `localStorage`, so due cards are waiting next time you open the app.
  The **↺ Reset** button in the stats bar wipes the schedule (after a confirm)
  so every card is due immediately — handy for running through everything again.
- **Zones** — a **🗂 Zones** menu (available in all four modes) lets you toggle the
  traditional symbol groupings on and off: ㄅㄆㄇㄈ Labials, ㄉㄊㄋㄌ Alveolars,
  ㄍㄎㄏ Velars, ㄐㄑㄒ Palatals, ㄓㄔㄕㄖ Retroflex, ㄗㄘㄙ Sibilants, the vowel
  groups, and the medials. Only the enabled zones appear in the card grid, and
  the quiz draws its questions (and answer choices) from just those zones.
  Selections are remembered between visits.
- **Quiz mode** — multiple-choice questions with score and streak tracking,
  two directions (symbol → pinyin or pinyin → symbol), keyboard shortcuts
  (`1`–`4` to answer, `Enter` for next), and a 🔊 button that pronounces the
  example word using the browser's built-in speech (Traditional Chinese voice).
  The quiz size adapts to whichever zones you have enabled.
- **Keyboard mode** — type each symbol on a QWERTY keyboard that mirrors the
  Apple Zhuyin (Dachen) sticker layout (`1`=`ㄅ`, `q`=`ㄆ`, `a`=`ㄇ`, `z`=`ㄈ`, …).
  A target word is shown with a ghost guide; press the matching key (or tap the
  on-screen keycap) and the symbol drops in. Every syllable ends with its tone
  key — `Space`=1st, `6`=2nd (ˊ), `3`=3rd (ˇ), `4`=4th (ˋ), `7`=neutral (˙).
  Wrong keys flash red without advancing; score, streak, and an end-of-session
  summary are tracked. The on-screen keyboard is staggered like a real keyboard
  and fits the screen width — phone-friendly, with a wide space bar for tapping.
  Use the 🎯 Challenge button to hide the key hints and the 🔤 Letters button to
  hide the letter labels on the keys. The 🎵 Ignore Tones toggle skips the tone
  step — tone keys become harmless no-ops and the word completes after the last
  symbol — for practicing symbols alone. A key that's valid for the word but
  already typed gives a gentle gold shake instead of the red error shake (and
  doesn't count as a typo).
- **✏️ Practice mode** (Keyboard tab) — toggle the **✏️ Practice** button to reveal
  a text box + **Start** button. Type any Chinese sentence and press **Start**: the
  sentence is shown as a strip of characters and queued one-by-one onto the same
  keyboard. As you correctly type each character's zhuyin, that character gets
  **struck through** in the strip, and the current character is highlighted. Finish
  the sentence for a completion summary. Characters not in the dictionary are
  greyed out and skipped. The dictionary is a separate, expandable file —
  see [The dictionary](#the-dictionary-zhuyin-dictjs) below.

## The dictionary (`zhuyin-dict.js`)

Practice-mode character data lives in a standalone, expandable dictionary —
currently **2,563 characters**: the 吳卓源 / 精神分裂 test set plus the full
TOCFL (華語八千詞表) character lists for every band.

- **`zhuyin-dict.js`** — the data: one entry per character,
  `"字": { py: "zì", zy: "ㄗ" }` (pinyin with tone marks + bopomofo symbols
  without the tone mark). Generated — don't edit by hand.
- **`dict-src/*.tsv`** — human-editable sources: one character per line,
  `<char><TAB><pinyin>`. `test-set.tsv` is the original test sentence; the
  `tocfl-*.tsv` files (novice / band-a / band-b / band-c) hold the TOCFL
  vocabulary characters by band. Add a new TSV per word list as it grows.
- **`extract_tocfl.py`** — regenerates the `tocfl-*.tsv` files from the
  official SC-TOP 華語八千詞表 spreadsheet (`pip3 install pypinyin openpyxl`;
  it downloads the source ZIP if missing). Run `python3 extract_tocfl.py --all`.
- **`build_dict.py`** — regenerates the dictionary: `python3 build_dict.py`.
  It converts pinyin → zhuyin by rule and validates every run against 200+
  known-good readings (the app's 37 deck examples, the practice test set, and
  common characters covering every tricky rule), so a bad source line fails
  the build instead of shipping silently.

**Reading policy.** Each character's reading is resolved in this order: a
hand-adjudicated `CORRECTIONS` table (fixing a handful of typos and misaligned
cells in the official spreadsheet, e.g. 期 qí→qī), then the official list's
own single-character pinyin, then the most common dictionary reading
(pypinyin). Polyphonic characters carry the official annotation when there is
one, otherwise the most common reading. Every final reading is validated with
the builder's converter, so nothing unconvertible ships.

To add characters: append lines to the right TSV (or add a new one and list it
in `SOURCES` in `build_dict.py`), then re-run the builder. Characters already
in the dictionary are never overwritten — earlier sources win, so later bands
can only add.

## Radicals page (`radicals.html`)

The same cards / quiz / Anki pattern, applied to the radicals that make up
Traditional Chinese characters:

- **99 curated Kangxi radicals** (a phased core set of the 214), grouped into
  11 meaning families: People & Body, Nature & Sky, Plants, Animals,
  Food & Drink, Tools & Objects, Buildings & Places, Movement, Speech & Mind,
  Money & Treasure, Basics & Numbers.
- **Cards mode** — each card shows the radical glyph, its Kangxi number, stroke
  count and family badge; tap it for a detail popup with the name + pinyin,
  meaning, two or three example characters with pinyin, and confusion-buster
  tips (e.g. left 阝 = 阜 #170 "mound" vs right 阝 = 邑 #163 "city";
  礻 #113 "spirit/rites" vs 衤 #145 "clothing").
- **Quiz mode** — four directions, cycled with the ↻ button:
  glyph → meaning, meaning → glyph, glyph → name, and
  **character → radical** ("which radical is in this character?"). Same
  scoring/streak/keyboard shortcuts as the Zhuyin quiz, plus a **↺ Reset**
  button that restarts the current run.
- **Anki mode** — identical spaced-repetition flow (tap/swipe/keys `1` `2`
  `3`, ↺ Reset), with its own schedule store.
- **🗂 Families** — the radical-page equivalent of the Zhuyin zones menu:
  toggle families on/off and the grid, quiz, and Anki deck all narrow to what
  you enabled. Selections persist.
- Data is validated against Unicode's Unihan database (`kRSUnicode` radical
  membership + `kMandarin` pinyin for every example character), so no example
  is indexed under the wrong radical.

Progress is stored under separate `localStorage` keys
(`radicals-learned-v1`, `radicals-fams-v1`, `radicals-srs-v1`) — it never
mixes with the Zhuyin page's progress.

## TOCFL page (`tocfl.html`)

The official **TOCFL 華語八千詞表** (2024-09) vocabulary — **7,517 words**
across the 7 official levels (Novice 1/2, Level 1–5) — with four tabs:

- **詞彙 Vocabulary** — level sub-tabs (Novice 1 … Level 5, plus *All*), a
  category filter (the official 任務領域 domains for Novice 1–Level 2;
  keyword-derived categories for the upper levels), a search box, and a
  **🔀 Shuffle** button that scrambles the list (the order sticks to the
  current filter). A **Pinyin / Zhuyin** reading toggle switches the table's
  reading column and the card view between the two scripts.
  Toggle between **Table view** (word · reading · translation · category) and
  **Card view** (word + reading, tap for a detail popup with pinyin, zhuyin,
  level, category, meaning, part of speech, and a 🔊 button). In multi-character
  words, every character is individually clickable — tap 學 inside 學生 for the
  學 character card (reading, level, and every word it appears in).
- **小測 Quiz** — multiple choice in three directions (word → pinyin,
  word → meaning, pinyin → word), score/streak tracking, keys `1`–`4` +
  `Enter`, and a **↺ Reset** button. Switching the Vocabulary tab's reading
  toggle to Zhuyin turns the directions into **word → zhuyin / zhuyin → word**
  for zhuyin practice; answer options always match the prompt's syllable count
  (a two-syllable word never gets one-syllable distractors). A **📚 Word Bank**
  button lets you type the characters you know; the quiz then only tests words
  built entirely from those characters, and the **🗂 Levels** (zone) filter is
  disabled while the bank is in use.
- **復習 Anki** — the same pool as the quiz (word bank / levels apply), with
  tap/swipe/keys reveal-and-grade spaced repetition and its own schedule
  store (`tocfl-srs-v1`). The flipped back shows the original word again
  alongside its reading and meaning.
- **🔊 Auto-hear** — the same Auto toggle as the Zhuyin page, in three places:
  Vocabulary (says the word when you open it — table row or card), Quiz (says
  the word right after you pick an answer), and Anki (says the word when you
  reveal).
- **程度 Level** — paste any Chinese text (a song lyric, an article) and press
  **Analyze difficulty**: every character is classified by its first appearance
  level in the official list, shown as a stacked bar + percentage chips
  (e.g. *Novice 1 72% | Novice 2 12% | …*), a dominant-band summary, and the
  list of characters not in the 八千詞表. The pasted text is also rendered
  inline with each character highlighted in its level's color (green for
  Novice 1, warming to red for Level 5, grey for unlisted).

Word data lives in **`tocfl-data.js`** (generated — don't edit by hand).
Regenerate with `python3 build_tocfl_data.py` (needs the official xlsx and a
CC-CEDICT download; see the script header).

**Data & licensing.** Words, pinyin, parts of speech and the Novice–Level-2
categories come from the official SC-TOP 華語八千詞表. English translations come
from **CC-CEDICT** (© CC BY-SA 4.0, https://creativecommons.org/licenses/by-sa/4.0/);
zhuyin is derived from the official pinyin. `tocfl-data.js` and the repo carry
the attribution accordingly.

Progress is stored under separate `localStorage` keys
(`tocfl-bank-v1`, `tocfl-levels-v1`, `tocfl-srs-v1`) — it never mixes with the
other pages' progress.

## Lessons page (`lessons.html`)

A mobile-first lesson player for **L01 · Zhuyin Foundations**, generated from
the Obsidian study vault (weekly plans, per-symbol notes, dictionary notes):

- **Weeks** — filter everything to one week (W01 ㄅㄆㄇㄈㄉㄊㄋ · W02 ㄍㄎㄏㄐㄑㄒ ·
  W03 ㄚㄛㄝㄞㄟ · W04 ㄦㄢㄤㄥㄧㄩ) or study all of L01; per-week progress
  counts in the chips.
- **📇 Cards** — symbol grid + this week's character cards. Tap for a detail
  sheet: symbols marked ✎ show the full vault note (sound, mouth feel, contrast
  pair, example word, drill); characters show definition + example sentences
  from the dictionary notes, with a 🔊 button.
- **🎯 Quiz** — three directions (symbol → sound, sound → symbol, word →
  symbol), score/streak, keys `1`–`4` + `Enter`.
- **🔁 Review** — Anki-style spaced repetition over symbols *and* characters
  (Again / Okay / Easy, tap or keys `1` `2` `3`), with its own schedule store;
  a **↺ Reset schedule** button wipes it.
- **ℹ Info** — the lesson plan: goals, the 20-minute daily shape, and the
  week table.

The file is **generated** — don't edit it by hand. It is built from the vault
by `flashcards/build_lessons_app.py` + `lessons_template.html` (kept beside
the study notes); re-run the builder and re-upload whenever the vault notes
change. Progress is stored under `l01-learned-v1` / `l01-srs-v1` / `l01-prefs-v1`.

## Host on GitHub Pages

1. Create a new repository on GitHub (e.g. `zhuyin-flashcards`).
2. Upload `index.html`, `zhuyin-dict.js`, `radicals.html`, `tocfl.html`,
   `tocfl-data.js`, `lessons.html` (and this README) to the repository root —
   `index.html` needs `zhuyin-dict.js` beside it and `tocfl.html` needs
   `tocfl-data.js`:
   - via the web UI: *Add file → Upload files*, or
   - via git:
     ```bash
     cd zhuyin-flashcards
     git init
     git add .
     git commit -m "Zhuyin flashcards"
     git branch -M main
     git remote add origin git@github.com:YOUR_NAME/zhuyin-flashcards.git
     git push -u origin main
     ```
3. In the repository: **Settings → Pages**.
4. Under **Source**, choose **Deploy from a branch**, pick branch `main` and
   folder `/ (root)`, then **Save**.
5. Wait a minute — the site goes live at:

   ```
   https://YOUR_NAME.github.io/zhuyin-flashcards/
   ```

That's it. There is nothing to build; GitHub serves the file as-is.

## Notes

- Audio uses the Web Speech API (`zh-TW`). Availability varies by browser/OS;
  on machines without a Chinese voice the 🔊 button simply does nothing.
- **Firefox-based browsers** (Firefox itself and forks like Zen) have unreliable
  Web Speech TTS, so every 🔊 Hear it / 🔊 Auto button is hidden there
  automatically. Speech works in Safari and Chromium-based browsers.
- "Learned" progress, zone selections, and the Anki review schedule are stored
  per-browser in `localStorage` — they are not synced between devices.
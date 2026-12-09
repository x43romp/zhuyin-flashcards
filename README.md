# 注音符號 · Zhuyin Flashcards + 部首 · Radicals Flashcards

Two single-file web apps for learning Traditional Chinese, side by side:

- **`index.html`** — the 37 Zhuyin (Bopomofo) phonetic symbols.
- **`radicals.html`** — 99 core radicals of the 214 Kangxi set.

No build step, no dependencies — each page is one self-contained HTML file,
and a nav bar in the top-right of each page links to the other.

## Features

- **Flip mode** — browse all 37 symbols in a card grid; tap a card to flip it and
  see the pinyin, an example word with tone marks, an English meaning, and a
  pronunciation hint. Cards you flip are marked *learned* (saved in your browser
  via `localStorage`). A **🔀 Shuffle** button scrambles the card order (your
  *learned* marks stay attached to the right symbols).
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
  hide the letter labels on the keys.
- **✏️ Practice mode** (Keyboard tab) — toggle the **✏️ Practice** button to reveal
  a text box + **Start** button. Type any Chinese sentence and press **Start**: the
  sentence is shown as a strip of characters and queued one-by-one onto the same
  keyboard. As you correctly type each character's zhuyin, that character gets
  **struck through** in the strip, and the current character is highlighted. Finish
  the sentence for a completion summary. Characters outside the built-in test set
  are greyed out and skipped (the shipped test set covers 吳卓源精神分裂); the queue
  system is designed to be extended to a full dictionary later.

## Radicals page (`radicals.html`)

The same flip / quiz / Anki pattern, applied to the radicals that make up
Traditional Chinese characters:

- **99 curated Kangxi radicals** (a phased core set of the 214), grouped into
  11 meaning families: People & Body, Nature & Sky, Plants, Animals,
  Food & Drink, Tools & Objects, Buildings & Places, Movement, Speech & Mind,
  Money & Treasure, Basics & Numbers.
- **Flip mode** — each card shows the radical glyph, its Kangxi number, stroke
  count and family badge; flip it for the name + pinyin, meaning, two or three
  example characters with pinyin, and confusion-buster tips (e.g. left 阝 =
  阜 #170 "mound" vs right 阝 = 邑 #163 "city"; 礻 #113 "spirit/rites" vs
  衤 #145 "clothing").
- **Quiz mode** — four directions, cycled with the ↻ button:
  glyph → meaning, meaning → glyph, glyph → name, and
  **character → radical** ("which radical is in this character?"). Same
  scoring/streak/keyboard shortcuts as the Zhuyin quiz.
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

## Host on GitHub Pages

1. Create a new repository on GitHub (e.g. `zhuyin-flashcards`).
2. Upload `index.html`, `radicals.html` (and this README) to the repository root:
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
- "Learned" progress, zone selections, and the Anki review schedule are stored
  per-browser in `localStorage` — they are not synced between devices.
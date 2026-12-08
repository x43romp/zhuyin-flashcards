# 注音符號 · Zhuyin Flashcards

A single-file web app for learning the 37 Zhuyin (Bopomofo) phonetic symbols.
No build step, no dependencies — just one `index.html`.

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

## Host on GitHub Pages

1. Create a new repository on GitHub (e.g. `zhuyin-flashcards`).
2. Upload `index.html` (and this README) to the repository root:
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
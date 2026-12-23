---
name: visualize
description: Turns a confusing programming concept, code path, bug or architecture into a short (≤60s) narrated, self-playing cartoon lesson in one HTML file. Use when the user asks for an animated, cartoon or video-style explanation, or is still confused after a text answer. For static diagrams or schemas use visualize-diagrams instead.
---

# VISUALIZE: explain code with a short cartoon

## What you make

One self-contained HTML file that **plays by itself like a cartoon**. Characters (the real components, given eyes and a personality) walk, talk in speech bubbles, react and hand things to each other while a camera follows the action. A **narrator voice reads every subtitle aloud**, and cartoon **sound effects** (pop, boing, ding, whoosh…) mark the key moments. The viewer clicks "▶ Play with sound" once, because browsers block audio before a click. After that nobody clicks "next": it plays from start to finish, 30–60 s, and the viewer can still pause, scrub, mute or replay. The last scene shows the real code with the key lines highlighted in sync.

**Language: English by default** for subtitles, narration, bubbles and recap, with `<html lang="en">`. Use another language only if the user asks for it, and then set `lang` to match so the narrator speaks it.

## When to activate

- The user asks for a visual or animated explanation, a walkthrough, or a short "video" of a technical topic.
- The user is still confused about a non-trivial mechanism (async flow, middleware, joins, state, request lifecycle, a bug and its fix) after a text answer, or says so about code they shared.

Do not activate for factual questions, syntax reminders or one-line fixes, or when the user wants a diagram, schema or Mermaid chart (that is the `visualize-diagrams` skill). When unsure, answer in text and offer the cartoon in one line.

## Keep it lean

- This skill is self-sufficient. Do not load other skills (video, browser, design, charting) unless the user asks.
- Build from `assets/lesson-template.html`. It already contains the player, start screen, subtitles, narrator (it picks the most natural voice the browser has), sound effects, reduced-motion mode and the animation engine. **Do not rewrite or read the engine closely**: only replace the three marked regions. Read the engine's header comment for the API if you need it.
- One file, one version. No extra files, no installs, no MP4 unless asked.
- Do not open the user's own browser to test.

## Workflow

### 1. Find the one idea
From the user's code, task or error, decide the single thing they must understand and what happens first, next and last. Read their code if it is available. Do not invent behavior. The story must match the real semantics: for example, an async function runs synchronously until its first `await`. If one key fact is missing, ask one question. Otherwise assume and say so in the recap.

### 2. Cast and storyboard
- **Cast:** each real component becomes a character or a place. Examples: the request is an envelope with feet, middleware is a guard with a gate, the endpoint is a building with eyes, an async function is a chef, the event loop is a juggling robot, a Promise is a ticket. Give each one a sign or label with its real name.
- **Storyboard:** 4–6 scenes, total ≤ 60 s. Typical shape: title (≈5 s) → the normal flow, one beat at a time → the interesting twist (an error, a rejection, a pause) → the real code with synced highlights (≈10 s). Each scene has one subtitle of about 14 words or fewer, written to be **spoken**: a natural sentence that is short enough to say in the scene's time (about 2.5 words per second; the player waits for the narrator if needed). If the subtitle contains code that reads badly aloud, add `say:` with a speakable version (`call_next(request)` → "call next"). Speech bubbles have 2–5 words and stay silent apart from a soft blip.

### 3. Animate like a cartoon
Use the engine helpers (all time-based, in seconds):
- `L.camera('#cam', ...)` follows the action: zoom in (1.4–1.8) on whoever is acting, pull back (≈1.0) to show cause and effect.
- `L.tween` + `L.bob` for walking. Use `'back'` for overshoot. Squash on stop or landing (`sy .85, sx 1.1` for 0.12 s, then back).
- `L.say` for speech bubbles, `L.pop` for things appearing (stamps, tags, icons), `L.shake` for effort or anger.
- `L.blink` on every pair of eyes, `L.breathe` on idle characters, so nothing looks frozen.
- `L.sfx([[t, 'pop'], ...])`: 10–25 effects on the key moments, such as `pop` for appear, `thud` for a stop or stamp, `whoosh` for fast moves, `boing` for jumps, `ding`/`chime` for success, `buzz` for errors. Don't put one on every frame.
- One main action at a time. Hold each beat 1–2 s so it can be read. Keep subtitles in sync with what is on screen.
- Ground line y=430, viewBox 960×540. Keep bubbles and labels clear of each other and inside the camera's view.

### 4. Build
1. Copy `assets/lesson-template.html` to `visual-lessons/<topic>/index.html` in the user's project, or to the working directory if there is none.
2. Set `<title>`, `lang`, and the kicker in `.top`.
3. Replace the SVG region (backdrop, `<g id="cam">` world with characters, title card, `#dim`, `#code`, `#callout`), the recap and quiz region, and the timeline script.
4. It must stay fully offline: no CDN, fonts, images or network calls.
5. Optional human-voice bake: if `piper` (with a voice model) or a macOS Premium/Enhanced voice is already available, run `python3 scripts/narrate.py <index.html>` once. It embeds a natural narrator so the lesson sounds the same in every browser. If it says no natural voice is available, keep the browser voice; do not install anything.

### 5. Verify once
- Scene times are ascending and the last scene ends ≤ 60 s. Every element id used in the timeline exists (the engine warns `VISUALIZE: missing element` in the console).
- If Playwright or a headless browser is already available: open `index.html?record`, call `lesson.seek(t)` and screenshot `#frame` at 5–6 key moments. Check for overlapping bubbles or labels, things cut off by the camera, and console errors. Fix them, then stop.
- If no headless browser is available, say the file was not browser-tested.

### 6. Respond briefly
What the cartoon shows (one line), the file and how to open it (double-click; it autoplays), a 1–3 sentence text summary of the idea, and any assumptions. Do not paste the HTML into chat.

## Video export (only on request)
If the user asks for MP4 and both `ffmpeg` and Playwright are already installed, run `python3 scripts/record.py <index.html> <out.mp4>`. It renders frame by frame with exact timing, with subtitles, sound effects and narration (the baked clips, or the best local voice: Piper, macOS `say`, Windows SAPI, espeak or flite). Tell the user which voice was used; if it was robotic, say that Piper gives a natural one. Otherwise say the HTML is ready and can be screen-recorded. Never claim a video exists when it does not.

## Quality bar
A beginner should be able to say who the parts are, what happens first, next and last, why, and where it appears in the real code. One accurate, charming cartoon beats a flashy, shallow one.

# VISUALIZE: code explained visually

Two agent skills:

- **`visualize`**: a narrated, one-minute **cartoon** (characters, voice, sound effects).
- **`visualize-diagrams`**: an **explainer page with diagrams** (architecture, flowcharts, sequence diagrams, trees), linked to the real code, with no animation. Hover a box to see what it does and which lines implement it, click through numbered steps, and download any diagram as SVG/PNG. For READMEs and PRs it writes Mermaid instead.

Both are single offline HTML files, with no CDN or libraries, in English by default.

## The cartoon skill (`visualize`)

An agent skill that turns confusing code, concepts, bugs and architecture into a short **self-playing cartoon**: characters walk, talk in speech bubbles and hand things to each other, a camera follows the action, a narrator reads every subtitle aloud over cartoon sound effects, and the last scene shows the real code with synced highlights. One click on "▶ Play with sound" and it plays to the end, with no "next" button. Viewers can still pause, scrub, mute and replay. Lessons are in English by default.

Everything lives in one offline HTML file (no CDN, no libraries). MP4 export is optional.

## What's inside

```text
visualize-skill/
├── skills/visualize/                  ← the cartoon skill
│   ├── SKILL.md                       instructions for the agent
│   ├── assets/lesson-template.html    player + animation engine + tiny demo scene
│   └── scripts/
│       ├── narrate.py                 optional: bake a natural narrator voice into the HTML (Piper / macOS Premium)
│       └── record.py                  optional: render to MP4 with voice + effects (needs Playwright + ffmpeg)
├── skills/visualize-diagrams/         ← the diagrams skill
│   ├── SKILL.md
│   └── assets/explainer-template.html page styles + diagram engine + demo flow/sequence/tree
├── examples/
│   ├── middleware/index.html          cartoon: FastAPI middleware, 56 s
│   ├── async-await/index.html         cartoon: JavaScript async/await, 56 s
│   └── diagrams-middleware/index.html diagrams: FastAPI middleware
├── LICENSE
└── README.md
```

The agent copies the template and only writes the characters, the story timeline and the recap. The engine is already in the template, so each lesson costs few tokens and plays reliably.

## Install

**Claude Code (personal, both skills):**
```bash
mkdir -p ~/.claude/skills && cp -R skills/visualize skills/visualize-diagrams ~/.claude/skills/
```
Or unzip the packages: `unzip visualize.skill -d ~/.claude/skills/` and `unzip visualize-diagrams.skill -d ~/.claude/skills/`.

**Claude Code (one project):** copy the folders to `.claude/skills/` in that project.

**GitHub Copilot:** copy them to `.github/skills/` in your project.

**Claude.ai:** upload `visualize.skill` and `visualize-diagrams.skill` in Skills settings, where custom Skills are available.

## Use

Ask naturally:

- "I don't get middleware, show me as a cartoon."
- "Explain this async bug visually."
- "Make a one-minute animated explanation of how this JOIN works."

The agent writes `visual-lessons/<topic>/index.html`. Open it in a browser and it starts playing.

**Controls:** Space = play/pause · R = restart · ← / → = jump 5 s · click or drag the timeline to scrub · 🔊 mutes or unmutes voice and effects · the voice menu picks another narrator. With *reduce motion* turned on, it shows the steps as a list until you press Play.

## Getting a human-sounding voice

The player picks the most natural English voice the browser has, and remembers the one you choose in the voice menu. From most to least human:

- **Microsoft Edge** (Windows and Mac): the "… Online (Natural)" voices (Aria, Jenny, Guy, Ava, Andrew…) sound almost human. They need an internet connection.
- **Chrome**: "Google US English" / "Google UK English" (needs internet).
- **Safari / Mac**: download a better voice once in *System Settings → Accessibility → Spoken Content → System voice → Manage Voices* (for example Ava, Zoe or Evan, the *Premium* or *Enhanced* versions).

To make a lesson sound the same everywhere, even offline, bake the narrator into the file:

```bash
python3 skills/visualize/scripts/narrate.py visual-lessons/<topic>/index.html --piper-model en_US-lessac-medium.onnx
```

This works with [Piper](https://github.com/rhasspy/piper), a free, offline neural voice, or on a Mac that has a Premium/Enhanced voice (then no flag is needed). It adds about 200 KB to the file. If only robotic voices are available, it leaves the file alone so the browser voice is used.

## Video

`python3 skills/visualize/scripts/record.py visual-lessons/<topic>/index.html lesson.mp4` renders frame by frame at exact timing, with subtitles, sound effects and narration. It uses the baked voice if there is one, otherwise the best local voice.

## How the animation works

Every frame is a pure function of time `t`, so playback, scrubbing and recording are always in sync. Main helpers:

| Helper | What it does |
|---|---|
| `L.tween(sel, keys)` | keyframes for x, y, scale, squash, rotation, opacity, with easing (`back`, `bounce`, `elastic`…) |
| `L.camera('#cam', keys)` | pans and zooms the world to follow the action |
| `L.bob` / `L.blink` / `L.breathe` / `L.shake` | walking bounce, blinking, idle breathing, shaking |
| `L.say(sel, lines)` | speech bubbles that size themselves to the text |
| `L.pop`, `L.text`, `L.cls` | things popping in, changing text, toggling classes |
| `L.sfx([[t, 'pop'], …])` | sound effects: pop, blip, boing, ding, chime, whoosh, thud, buzz, step |
| scene `caption` / `say` | subtitle, read aloud by the narrator (`say` = different spoken text) |

The full API is in the comment at the top of the engine inside `assets/lesson-template.html`.

## The diagrams skill (`visualize-diagrams`)

Ask for example: "draw me a diagram of how auth works in this repo", "make a sequence diagram of this checkout flow", "show the component tree of this page", or "add a Mermaid diagram of this to the README".

The agent writes `visual-lessons/<topic>/index.html`. Diagrams are described as data and laid out by the engine:

```js
D.flow('#overview', { title: 'Request path', code: '#code',
  nodes: [{ id: 'client', label: 'Client', kind: 'actor', col: 0, row: 1 },
          { id: 'mw', label: 'Middleware', sub: 'check_and_time()', color: 'purple', col: 1, row: 1, lines: [7, 8], info: 'runs first' }],
  edges: [{ from: 'client', to: 'mw', label: 'request' }],
  steps: [{ text: 'A request arrives.', hot: ['client', 'client>mw', 'mw'] }] });
D.sequence('#timeline', { actors: [...], items: [{ from, to, label, reply }, { note, over }, { divider }] });
D.tree('#tree', { root: { label, children: [...] } });
D.code('#code', source, { lang: 'py', title: 'main.py' });
```

Node kinds: box, actor, db, queue, decision, start, end, note, code. Colors: blue, green, purple, orange, red, yellow, gray, pink, teal. The full API is in the comment at the top of the engine in `explainer-template.html`.

## Design principles

1. Characters stand for real components, and each is labelled with its real name.
2. One lesson = one idea, ≤ 60 s.
3. Squash and stretch, anticipation, overshoot and a following camera: motion explains, it doesn't just decorate.
4. Never invent behavior: the story must match the real semantics of the code.

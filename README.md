# VISUALIZE

**Agent skills that explain code visually**: as a narrated one-minute cartoon, or as an interactive page of diagrams linked to the real code.

Works with **Claude Code**, **Claude.ai** and **GitHub Copilot**. Every lesson is a single offline HTML file: no CDN, no libraries, no build step.

[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

| `visualize`: cartoon | `visualize-diagrams`: schemes |
|---|---|
| ![Cartoon lesson](docs/cartoon-demo.gif) | ![Diagram](docs/diagram-demo.png) |
| Characters, camera, narrator voice and sound effects. Plays by itself, ≤ 60 s. | Architecture, flowcharts, sequence diagrams and trees. Hover a box to see what it does and its lines of code. |

---

## Contents

- [Install](#install)
  - [Option A: git clone (recommended)](#option-a-git-clone-recommended)
  - [Option B: without git (one command)](#option-b-without-git-one-command)
  - [Option C: download the .skill files](#option-c-download-the-skill-files)
  - [Option D: download ZIP from GitHub](#option-d-download-zip-from-github)
  - [Claude.ai and GitHub Copilot](#claudeai-and-github-copilot)
- [Check that it works](#check-that-it-works)
- [Use](#use)
- [The cartoon skill](#the-cartoon-skill-visualize)
- [The diagrams skill](#the-diagrams-skill-visualize-diagrams)
- [Update and uninstall](#update-and-uninstall)
- [Repository layout](#repository-layout)
- [FAQ](#faq)

---

## Install

Skills are just folders. Claude Code looks for them in:

| Scope | Folder |
|---|---|
| You, in every project | `~/.claude/skills/` (Windows: `%USERPROFILE%\.claude\skills\`) |
| One project only, shared with your team via git | `.claude/skills/` inside the project |

Each skill must end up as `…/skills/<name>/SKILL.md`. Install one skill or both.

### Option A: git clone (recommended)

**macOS / Linux**
```bash
git clone https://github.com/mhingan/visualize.git
mkdir -p ~/.claude/skills
cp -R visualize/skills/visualize visualize/skills/visualize-diagrams ~/.claude/skills/
```

**Windows (PowerShell)**
```powershell
git clone https://github.com/mhingan/visualize.git
New-Item -ItemType Directory -Force "$HOME\.claude\skills" | Out-Null
Copy-Item -Recurse -Force visualize\skills\* "$HOME\.claude\skills\"
```

**Tip (auto-update):** on macOS or Linux, link the skills instead of copying them. Then `git pull` updates them in place:
```bash
ln -s "$PWD/visualize/skills/visualize" ~/.claude/skills/visualize
ln -s "$PWD/visualize/skills/visualize-diagrams" ~/.claude/skills/visualize-diagrams
```

### Option B: without git (one command)

**macOS / Linux**
```bash
mkdir -p ~/.claude/skills && curl -sL https://github.com/mhingan/visualize/archive/refs/heads/main.tar.gz \
  | tar -xz -C ~/.claude/skills --strip-components=2 visualize-main/skills
```

**Windows (PowerShell)**
```powershell
$t = "$env:TEMP\visualize"; New-Item -ItemType Directory -Force "$HOME\.claude\skills" | Out-Null
Invoke-WebRequest https://github.com/mhingan/visualize/archive/refs/heads/main.zip -OutFile "$t.zip"
Expand-Archive "$t.zip" -DestinationPath $t -Force
Copy-Item -Recurse -Force "$t\visualize-main\skills\*" "$HOME\.claude\skills\"
```

### Option C: download the .skill files

Each `.skill` file is a ZIP that contains one skill folder.

```bash
mkdir -p ~/.claude/skills && cd ~/.claude/skills
curl -LO https://github.com/mhingan/visualize/raw/main/visualize.skill
curl -LO https://github.com/mhingan/visualize/raw/main/visualize-diagrams.skill
unzip -o visualize.skill && unzip -o visualize-diagrams.skill && rm *.skill
```

You can also click [`visualize.skill`](visualize.skill) or [`visualize-diagrams.skill`](visualize-diagrams.skill) on GitHub, then **Download raw file**, and unzip it into `~/.claude/skills/`. On Windows, rename it to `.zip` first if Explorer will not open it.

### Option D: download ZIP from GitHub

1. Click **Code → Download ZIP** at the top of this page.
2. Unzip it.
3. Copy the folders `skills/visualize` and/or `skills/visualize-diagrams` into `~/.claude/skills/`.

### Claude.ai and GitHub Copilot

- **Claude.ai:** download `visualize.skill` and/or `visualize-diagrams.skill` (Option C) and upload them in Claude's settings under **Skills**, if your plan or organization allows custom skills.
- **GitHub Copilot:** copy the skill folders into `.github/skills/` in your repository.

---

## Check that it works

1. **Start a new Claude Code session**, because skills are loaded when a session starts.
2. Check the files are in place:
   ```bash
   ls ~/.claude/skills/visualize/SKILL.md ~/.claude/skills/visualize-diagrams/SKILL.md
   ```
3. Ask Claude: *"What skills do you have?"* It should list `visualize` and `visualize-diagrams`.

If `SKILL.md` ended up one folder too deep (for example `skills/visualize/visualize/SKILL.md`), move the inner folder up one level.

---

## Use

Just ask in plain words. Claude picks the right skill.

| You say… | You get |
|---|---|
| "I don't get middleware, explain it as a cartoon" | `visualize`: an animated, narrated lesson |
| "Make a short animated video explaining this async bug" | `visualize` (+ MP4 if you ask and the tools are installed) |
| "Draw a diagram of how auth works in this repo" | `visualize-diagrams`: an interactive explainer page |
| "Sequence diagram of the checkout flow" | `visualize-diagrams` |
| "Add a Mermaid diagram of this to the README" | `visualize-diagrams` writes Mermaid into the Markdown |

Lessons are saved to `visual-lessons/<topic>/index.html` in your project. Open the file in a browser. Lessons are in **English by default**; ask for another language if you want one.

Try the examples first: download [`examples/middleware/index.html`](examples/middleware/index.html), [`examples/async-await/index.html`](examples/async-await/index.html) or [`examples/diagrams-middleware/index.html`](examples/diagrams-middleware/index.html) (**Download raw file**) and open them locally. GitHub shows HTML files as source code, not as pages.

---

## The cartoon skill (`visualize`)

A self-playing cartoon of up to 60 seconds. Components become characters: the request is an envelope with feet, the middleware is a guard with a gate, the endpoint is a building with eyes. They walk, talk in speech bubbles and react, a camera follows the action, and the last scene shows the real code with synced highlights.

- **Sound:** a narrator reads every subtitle aloud, with cartoon sound effects. Browsers only allow sound after one click, so the lesson opens with **▶ Play with sound**. After that it plays to the end, with no "next" button.
- **Controls:** Space = play/pause · R = restart · ← / → = jump 5 s · drag the timeline to scrub · 🔊 = mute · a voice menu to pick another narrator.
- **Accessibility:** with *reduce motion* turned on, the lesson does not autoplay and shows the steps as a list.

### Getting a human-sounding voice

The player picks the most natural English voice your browser has. From most to least human:

1. **Microsoft Edge**: the "… Online (Natural)" voices (Aria, Jenny, Guy, Ava, Andrew…). They need an internet connection.
2. **Chrome**: "Google US English" / "Google UK English" (needs internet).
3. **Safari / macOS**: download a better voice once in *System Settings → Accessibility → Spoken Content → System voice → Manage Voices* (Ava, Zoe or Evan, the **Premium** or **Enhanced** versions).

To make a lesson sound the same everywhere, even offline, **bake the voice into the file** with [Piper](https://github.com/rhasspy/piper), a free, offline neural voice:
```bash
python3 ~/.claude/skills/visualize/scripts/narrate.py visual-lessons/<topic>/index.html --piper-model en_US-lessac-medium.onnx
```
On a Mac with a Premium or Enhanced voice installed, no flag is needed. If only robotic voices are available, the script leaves the file alone.

### Export to MP4 (optional)

Needs Python 3, [Playwright](https://playwright.dev/python/) with Chromium, and [ffmpeg](https://ffmpeg.org/).
```bash
python3 ~/.claude/skills/visualize/scripts/record.py visual-lessons/<topic>/index.html lesson.mp4
```
It renders frame by frame at exact timing, with subtitles, sound effects and narration.

---

## The diagrams skill (`visualize-diagrams`)

An explainer page instead of an animation: a one-sentence summary, 1–3 diagrams with a short paragraph each, the real code, and a recap with a quick check.

- **Diagram types:** architecture and flowcharts (boxes, groups, databases, queues, decisions, start/end), sequence diagrams, trees, and state machines.
- **Interactive:** hover or tap a box or arrow to see what it does and highlight its lines in the code panel. A numbered list of steps under a diagram highlights one path at a time (← / → keys work too).
- **Export:** an **SVG** and a **PNG** button on every diagram. The page also prints cleanly to PDF.
- **Mermaid:** for READMEs, docs and PRs it writes Mermaid code blocks, which GitHub renders.

Claude writes the diagrams as data and the built-in engine lays them out, so pages stay small and consistent:

```js
D.flow('#overview', { title: 'Request path', code: '#code',
  nodes: [{ id: 'client', label: 'Client', kind: 'actor', col: 0, row: 1 },
          { id: 'mw', label: 'Middleware', sub: 'check_and_time()', color: 'purple', col: 1, row: 1, lines: [7, 8], info: 'runs first' }],
  edges: [{ from: 'client', to: 'mw', label: 'request' }],
  steps: [{ text: 'A request arrives.', hot: ['client', 'client>mw', 'mw'] }] });
```

The full API is documented at the top of the engine in [`explainer-template.html`](skills/visualize-diagrams/assets/explainer-template.html).

---

## Update and uninstall

**Update:** pull or download again, then copy the folders over the old ones. If you used symlinks (Option A tip), `git pull` is enough. Start a new session afterwards.
```bash
cd visualize && git pull && cp -R skills/visualize skills/visualize-diagrams ~/.claude/skills/
```

**Uninstall:**
```bash
rm -rf ~/.claude/skills/visualize ~/.claude/skills/visualize-diagrams
```

---

## Repository layout

```text
visualize/
├── skills/
│   ├── visualize/                       cartoon skill
│   │   ├── SKILL.md
│   │   ├── assets/lesson-template.html  player + animation engine + demo scene
│   │   └── scripts/
│   │       ├── narrate.py               optional: bake a natural voice into a lesson
│   │       └── record.py                optional: export a lesson to MP4
│   └── visualize-diagrams/              diagrams skill
│       ├── SKILL.md
│       └── assets/explainer-template.html  page styles + diagram engine + demo diagrams
├── examples/
│   ├── middleware/index.html            cartoon: FastAPI middleware
│   ├── async-await/index.html           cartoon: JavaScript async/await
│   └── diagrams-middleware/index.html   diagrams: FastAPI middleware
├── docs/                                README images
├── visualize.skill                      cartoon skill, packaged (ZIP)
├── visualize-diagrams.skill             diagrams skill, packaged (ZIP)
├── LICENSE
└── README.md
```

---

## FAQ

**Does it need internet or any install?**
No. Lessons are plain offline HTML files. Only the optional extras need something: MP4 export (Python, Playwright, ffmpeg) and a baked voice (Piper). The best browser voices in Edge and Chrome use the internet.

**Why do I have to click once before the cartoon plays?**
Browsers block sound until the user interacts with the page. After that one click the lesson plays to the end by itself.

**Claude doesn't use the skill.**
Start a new session, check the `SKILL.md` paths above, and ask explicitly, for example *"explain this as a cartoon"* or *"draw a diagram of this"*.

**Can I change the colors, characters or style?**
Yes. Ask Claude while it builds the lesson, or edit the templates in `skills/*/assets/`.

**Does it use a lot of tokens?**
No. Each skill is one short `SKILL.md`. The engines are already inside the templates, so Claude only writes the characters and story, or the diagram data. The skills do not load other skills or install anything.

---

## License

[MIT](LICENSE)

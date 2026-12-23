---
name: visualize-diagrams
description: Explains code, architecture, request flows, bugs or concepts with clear interactive diagrams (flowcharts, architecture, sequence diagrams, trees, state machines) linked to the real code, in one offline HTML page or as Mermaid in Markdown. Use when the user asks for a diagram, schema, scheme or visual overview, not an animation or video.
---

# VISUALIZE-DIAGRAMS: explain with schemes

## What you make

One self-contained HTML **explainer page**: a title, a one-sentence summary, 1–3 diagrams with a short paragraph each, the real code, and a short recap with a quick check. It does not animate. Instead the diagrams are interactive:
- hovering or tapping a box or arrow explains it and highlights its lines in the code panel;
- a numbered list of steps under a diagram highlights one path at a time;
- every diagram can be downloaded as SVG or PNG, and the page prints cleanly to PDF.

Write it in **English by default**, unless the user asks for another language.

**Markdown instead:** if the diagram is going into a README, docs, a PR or an issue, or the user asks for Mermaid, write Mermaid code blocks in the Markdown file instead (`flowchart LR`, `sequenceDiagram`, `stateDiagram-v2`, `erDiagram`, `classDiagram`). GitHub renders these. Keep the same rules: one idea per diagram, short labels, at most about 10 nodes.

## When to activate

- The user asks for a diagram, schema/scheme, flowchart, architecture overview or sequence diagram, or wants to "see the structure" of code or a system.
- The user is confused about how parts connect, what calls what, or in which order things happen.

Not for animated, cartoon or video explanations (that is the `visualize` skill), and not for one-line answers.

## Keep it lean

- Build from `assets/explainer-template.html`. It already contains the page styles and the diagram engine. **Do not rewrite the engine**: only replace the page body and the script at the bottom. The engine's header comment lists the whole API.
- You describe diagrams as data (nodes on a grid, edges, steps). The engine does the layout, arrows, labels, colors, hover, highlighting and export. Do not hand-draw SVG.
- One file. No libraries, CDN or network. Do not load other skills or install anything.

## Workflow

### 1. Find the one idea
From the user's code or question, decide the single thing the page must make clear. Read the relevant code. Do not invent behavior, and say so in the summary if you had to assume something.

### 2. Pick 1–3 diagrams
| The question is… | Use |
|---|---|
| What are the parts and how do they connect? What path does a request or data take? | `D.flow`: architecture or flowchart |
| In what order do things happen between parts? Who waits for whom? | `D.sequence` |
| What contains what? (folders, components, call tree, inheritance, DOM) | `D.tree` |
| What states can it be in, and what moves it between them? | `D.flow` with `start`/`end` kinds and labelled edges |
| Which branch runs? | `D.flow` with `decision` nodes |

Usually the page has a big-picture flow, plus a sequence or tree for the detail.

### 3. Write the specs
- **Layout (flow):** put the main path left → right on one row (`row: 1`, `col: 0, 1, 2…`). Put branches and errors on the row above or below, and send returns back with `via: 'below'`. Use fractional `col`/`row` to fine-tune. Wrap related nodes in `groups` (for example "FastAPI app" or "Browser").
- **Size:** at most about 10 nodes per diagram. Labels are 1–3 words, with `sub` for the real name (`check_and_time()`), and edge labels are 1–3 words. Split a bigger idea into two diagrams.
- **Meaning:** give every important node an `info` sentence (shown on hover), and give nodes, edges and messages `lines` pointing at the code panel. Add 3–6 `steps` that walk the main path and the interesting branch.
- **Kinds and colors:** `actor` for users or clients, `db`, `queue`, `decision`, `start`/`end`, `note`, `code`. Use color with meaning: green for success, red for errors or rejections, purple for the thing being explained. Don't color everything.
- **Code:** show the real code (trimmed to the relevant 10–30 lines) with `D.code`, called before the diagrams that link to it. Put it beside a narrow diagram in `<div class="two">`, or below a wide one.

### 4. Build
1. Copy `assets/explainer-template.html` to `visual-lessons/<topic>/index.html` in the user's project, or to the working directory if there is none.
2. Set `<title>`, the kicker, `h1` and the one-sentence `tldr`.
3. Replace the sections (each has an `h2`, 1–2 sentences telling the reader what to look at, and a diagram `div`), the recap and quiz, and the bottom script.

### 5. Verify once
- In the browser console, the engine warns about unknown node ids (`VISUALIZE-DIAGRAMS: …`).
- If Playwright or a headless browser is already available, screenshot the page at 1200 px and 390 px wide. Check that labels do not overlap boxes or each other, that arrows do not run through boxes, and that nothing is cut off. Fix it by moving nodes (`col`/`row`), using `via`, `exit`/`enter` or `exitAt`/`enterAt`, or splitting the diagram. Then stop.
- If no headless browser is available, say the page was not browser-tested.

### 6. Respond briefly
What the page shows (one line), the file and how to open it, a 1–3 sentence text summary of the idea, and any assumptions. Do not paste the HTML into chat.

## Quality bar
A reader should get the idea from the diagrams alone in under a minute, and find every box in the real code with one hover. Clear, labelled and accurate beats big and decorative.

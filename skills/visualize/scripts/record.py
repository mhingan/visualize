#!/usr/bin/env python3
"""Render a VISUALIZE lesson to MP4 with subtitles, narrator voice and sound effects.

Usage:  python3 record.py path/to/index.html out.mp4 [--fps 24] [--width 1280] [--mute]
        [--engine auto|piper|say|sapi|espeak|flite] [--piper-model model.onnx] [--voice NAME]
Voice:  uses the clips baked by narrate.py if the lesson has them; otherwise the best local
        engine (see narrate.py). Like the browser player, a scene holds its last frame until the
        narrator finishes the sentence.
Needs:  playwright (with Chrome/Chromium) and ffmpeg already installed. Installs nothing.
"""
import argparse, array, base64, json, math, os, pathlib, random, shutil, subprocess, sys, tempfile, wave

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import narrate  # noqa: E402

SR = 22050

def read_wav(path):
    with wave.open(path) as w: return array.array("h", w.readframes(w.getnframes()))

def synth(name):
    """Same sound effects as the browser engine (approximate), as float samples."""
    out = []
    def tone(kind, f0, f1, dur, vol, at=0.0):
        n, start, ph = int(dur * SR), int(at * SR), 0.0
        while len(out) < start + n: out.append(0.0)
        for i in range(n):
            t = i / SR; f = f0 * (f1 / f0) ** (t / dur); ph += 2 * math.pi * f / SR
            env = (t / .01) * vol if t < .01 else vol * (.0001 / vol) ** ((t - .01) / max(1e-3, dur - .01))
            s = math.sin(ph) if kind == "sine" else (1 if math.sin(ph) > 0 else -1) if kind == "square" else 2 / math.pi * math.asin(math.sin(ph))
            out[start + i] += s * env
    def noise(dur, vol):
        n, prev = int(dur * SR), 0.0
        while len(out) < n: out.append(0.0)
        for i in range(n):
            t = i / dur / SR; prev = prev * .6 + (random.random() * 2 - 1) * .4
            out[i] += prev * vol * (t / .3 if t < .3 else (1 - t) / .7)
    S = {"pop": lambda: tone("sine", 420, 1100, .1, .3), "blip": lambda: tone("sine", 900, 1250, .06, .1),
         "boing": lambda: (tone("triangle", 160, 520, .18, .3), tone("triangle", 520, 260, .25, .22, .17)),
         "ding": lambda: (tone("triangle", 1318, 1310, .9, .3), tone("sine", 2637, 2630, .6, .1)),
         "chime": lambda: (tone("sine", 880, 878, .35, .2), tone("sine", 1318, 1316, .5, .2, .13)),
         "whoosh": lambda: noise(.4, .3), "thud": lambda: (tone("sine", 150, 45, .2, .5), noise(.08, .2)),
         "buzz": lambda: (tone("square", 120, 110, .35, .07), tone("square", 123, 112, .35, .06)),
         "step": lambda: tone("sine", 220, 120, .05, .07)}
    S.get(name, lambda: None)()
    return out

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("html"); ap.add_argument("out")
    ap.add_argument("--fps", type=int, default=24); ap.add_argument("--width", type=int, default=1280)
    ap.add_argument("--mute", action="store_true"); ap.add_argument("--engine", default="auto"); ap.add_argument("--voice")
    ap.add_argument("--piper-model", default=os.environ.get("VISUALIZE_PIPER_MODEL")); ap.add_argument("--chrome")
    a = ap.parse_args()
    if not shutil.which("ffmpeg"): sys.exit("ffmpeg not found: the HTML lesson is ready, but MP4 export is not available here.")
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        sys.exit("playwright not found: the HTML lesson is ready, but MP4 export is not available here.")

    with sync_playwright() as pw, tempfile.TemporaryDirectory() as tmp:
        kw = {"executable_path": a.chrome} if a.chrome else {}
        for c in ("/usr/bin/google-chrome", "/usr/bin/chromium", "/usr/bin/chromium-browser"):
            if not kw and pathlib.Path(c).exists(): kw = {"executable_path": c}
        b = pw.chromium.launch(**kw)
        pg = b.new_page(viewport={"width": a.width, "height": int(a.width * 0.75)})
        pg.goto(pathlib.Path(a.html).resolve().as_uri() + "?record"); pg.wait_for_function("window.lesson")
        dur = pg.evaluate("lesson.duration")
        starts = pg.evaluate("lesson.scenes.map(s => s.t)") + [dur]
        lines = pg.evaluate("lesson.scenes.map((s, i) => lesson.lineOf(i))")
        sfx = pg.evaluate("lesson.sfxList")
        baked = json.loads(pg.evaluate("document.getElementById('narration').textContent") or "{}")

        # 1) narrator clips
        voice_wavs = [None] * len(lines); note = "muted"
        if not a.mute:
            if baked:
                for k, uri in baked.items():
                    src = os.path.join(tmp, f"b{k}"); pathlib.Path(src).write_bytes(base64.b64decode(uri.split(",", 1)[1]))
                    w = os.path.join(tmp, f"v{k}.wav"); narrate.run(["ffmpeg", "-y", "-i", src, "-ac", "1", "-ar", str(SR), "-sample_fmt", "s16", w])
                    voice_wavs[int(k)] = w
                note = "baked narration"
            else:
                eng = narrate.pick_engine(a.engine, a.piper_model)
                voice_wavs = narrate.make_clips(lines, eng, tmp, a.voice, a.piper_model)
                note = f"{eng} voice" + (" (robotic: bake a better one with narrate.py --piper-model)" if eng in narrate.ROBOTIC else "")
        vlen = [len(read_wav(w)) / SR if w else 0 for w in voice_wavs]

        # 2) scene timing: hold each scene until its sentence is finished (like the player)
        vstart, vt = [], 0.0
        for i in range(len(lines)):
            span = starts[i + 1] - starts[i]; vstart.append(vt); vt += max(span, vlen[i] + .3 if i < len(lines) - 1 else vlen[i])
        total = max(vt, dur)
        def video_time(t):
            i = max(j for j in range(len(lines)) if starts[j] <= t + 1e-9); return vstart[i] + (t - starts[i])

        # 3) mix audio
        mix = array.array("f", bytes(4 * (int(total * SR) + SR)))
        def put(samples, at, gain=1.0):
            o = int(at * SR)
            for i, s in enumerate(samples):
                if o + i < len(mix): mix[o + i] += s * gain
        for i, w in enumerate(voice_wavs):
            if w: put([s / 32768 for s in read_wav(w)], vstart[i], .95)
        if not a.mute:
            cache = {}
            for t, n in sfx: put(cache.setdefault(n, synth(n)), video_time(t), .8)
        peak = max(1.0, max(abs(x) for x in mix)); audio = os.path.join(tmp, "mix.wav")
        with wave.open(audio, "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
            w.writeframes(array.array("h", (int(x / peak * 32000) for x in mix)).tobytes())

        # 4) frames
        frame = pg.locator("#frame"); pg.evaluate("lesson.seek(0)"); box = frame.bounding_box()
        wd, ht = int(box["width"]) // 2 * 2, int(box["height"]) // 2 * 2
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(a.fps), "-i", "-",
                               "-i", audio, "-vf", f"crop={wd}:{ht}:0:0", "-c:v", "libx264", "-preset", "veryfast", "-crf", "22",
                               "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart", a.out],
                              stdin=subprocess.PIPE)
        last_t, png = None, None
        for k in range(int(total * a.fps) + 1):
            v = k / a.fps
            i = max(j for j in range(len(lines)) if vstart[j] <= v + 1e-9)
            t = min(starts[i] + (v - vstart[i]), starts[i + 1] - 1e-3 if i < len(lines) - 1 else dur)
            if t != last_t:
                pg.evaluate(f"lesson.seek({t})"); png = frame.screenshot(type="png"); last_t = t
            ff.stdin.write(png)
            if k % (a.fps * 10) == 0: print(f"  {v:5.1f}s / {total:.1f}s", flush=True)
        ff.stdin.close(); ff.wait(); b.close()
    if ff.returncode: sys.exit("ffmpeg failed")
    print(f"wrote {a.out} ({total:.1f}s, {note})")

if __name__ == "__main__":
    main()

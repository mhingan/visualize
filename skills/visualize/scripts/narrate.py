#!/usr/bin/env python3
"""Bake a natural-sounding narrator voice into a VISUALIZE lesson (one audio clip per scene).

Usage:  python3 narrate.py path/to/index.html [--engine auto|piper|say|sapi|espeak|flite]
                          [--piper-model en_US-lessac-medium.onnx] [--voice NAME] [--allow-robotic]

Without baked clips the lesson still talks, using the best voice the viewer's browser has.
Baking makes it sound the same, and natural, everywhere. Engines, most human first:
  piper  neural, offline, very natural. Needs `piper` + a voice model (--piper-model or
         $VISUALIZE_PIPER_MODEL). See https://github.com/rhasspy/piper
  say    macOS. Picks a Premium/Enhanced English voice if one is downloaded
         (System Settings > Accessibility > Spoken Content > Manage Voices).
  sapi   Windows built-in voices (PowerShell).
  sapi, plain macOS voices, espeak, flite: less natural than good browser voices, so they
         are baked only with --allow-robotic (record.py still uses them for MP4 audio).
Needs ffmpeg. Installs nothing. Edits the HTML in place.
"""
import argparse, base64, json, os, pathlib, re, shutil, subprocess, sys, tempfile

ROBOTIC = {"espeak", "flite"}

def run(cmd, **kw):
    return subprocess.run(cmd, check=True, capture_output=True, **kw)

def lesson_lines(html_path):
    """Read scene narration (say or caption) from the page with a headless browser if possible,
    else parse the Lesson({... scenes: [...]}) block with a regex."""
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw:
            kw = {}
            for c in ("/usr/bin/google-chrome", "/usr/bin/chromium", "/usr/bin/chromium-browser"):
                if pathlib.Path(c).exists(): kw = {"executable_path": c}; break
            b = pw.chromium.launch(**kw); pg = b.new_page()
            pg.goto(pathlib.Path(html_path).resolve().as_uri() + "?record"); pg.wait_for_function("window.lesson")
            lines = pg.evaluate("lesson.scenes.map((s, i) => lesson.lineOf(i))"); b.close(); return lines
    except Exception:
        src = pathlib.Path(html_path).read_text(encoding="utf-8")
        block = re.findall(r"scenes:\s*\[(.*?)\]\s*\}\s*\)", src, re.S)[-1]  # last one = the lesson, not the engine comment
        out = []
        for m in re.finditer(r"\{([^{}]*)\}", block):
            s = m.group(1)
            say = re.search(r"say:\s*(['\"`])(.*?)\1", s); cap = re.search(r"caption:\s*(['\"`])(.*?)\1", s)
            out.append((say or cap).group(2))
        return out

def pick_engine(want, piper_model):
    if want != "auto": return want
    if shutil.which("piper") and piper_model: return "piper"
    if sys.platform == "darwin" and shutil.which("say"): return "say"
    if os.name == "nt": return "sapi"
    if shutil.which("espeak-ng") or shutil.which("espeak"): return "espeak"
    return "flite"

def mac_voice(name=None):
    if name: return name
    out = run(["say", "-v", "?"], text=True).stdout.splitlines()
    en = [l for l in out if re.search(r"\sen[_-]", l)]
    rank = lambda l: (("Premium" in l) * 3 + ("Enhanced" in l) * 2 + bool(re.match(r"(Ava|Zoe|Samantha|Allison|Evan|Nathan|Tom|Susan)\b", l))
                      + ("en_US" in l) * .5)
    best = max(en, key=rank) if en else None
    return re.match(r"(.+?)\s{2,}", best).group(1).strip() if best else None

def tts(engine, text, out_wav, voice=None, piper_model=None):
    """Write mono 22.05 kHz 16-bit WAV of `text` to out_wav."""
    raw = out_wav + ".raw"
    if engine == "piper":
        run(["piper", "--model", piper_model, "--output_file", raw], input=text.encode())
    elif engine == "say":
        v = mac_voice(voice); cmd = ["say", "-o", raw + ".aiff", "-r", "175"] + (["-v", v] if v else []) + [text]; run(cmd); raw += ".aiff"
    elif engine == "sapi":
        ps = ("Add-Type -AssemblyName System.Speech; $s=New-Object System.Speech.Synthesis.SpeechSynthesizer;"
              "$v=$s.GetInstalledVoices()|%{$_.VoiceInfo}|?{$_.Culture.Name -like 'en*'}|select -First 1;"
              + (f"$s.SelectVoice('{voice}');" if voice else "if($v){$s.SelectVoice($v.Name)};")
              + f"$s.Rate=0;$s.SetOutputToWaveFile('{raw}');$s.Speak([IO.File]::ReadAllText('{raw}.txt'));$s.Dispose()")
        pathlib.Path(raw + ".txt").write_text(text, encoding="utf-8"); run(["powershell", "-NoProfile", "-Command", ps])
    elif engine == "espeak":
        run([shutil.which("espeak-ng") or "espeak", "-v", voice or "en-us", "-s", "160", "-w", raw, text])
    else:
        t = pathlib.Path(raw + ".txt"); t.write_text(text, encoding="utf-8")
        run(["ffmpeg", "-y", "-f", "lavfi", "-i", f"flite=textfile={t}:voice={voice or 'slt'}", raw + ".wav"]); raw += ".wav"
    run(["ffmpeg", "-y", "-i", raw, "-ac", "1", "-ar", "22050", "-sample_fmt", "s16", out_wav])

def encode_clip(wav):
    for codec, ext, mime in (("libmp3lame", "mp3", "audio/mpeg"), ("libopus", "ogg", "audio/ogg"), (None, "wav", "audio/wav")):
        out = wav[:-4] + "." + ext
        try:
            if codec: run(["ffmpeg", "-y", "-i", wav, "-c:a", codec, "-b:a", "48k", out])
            else: shutil.copy(wav, out)
            return f"data:{mime};base64," + base64.b64encode(pathlib.Path(out).read_bytes()).decode()
        except subprocess.CalledProcessError:
            continue

def make_clips(lines, engine, tmp, voice=None, piper_model=None):
    wavs = []
    for i, text in enumerate(lines):
        w = os.path.join(tmp, f"scene{i}.wav"); tts(engine, text, w, voice, piper_model); wavs.append(w)
    return wavs

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("html")
    ap.add_argument("--engine", default="auto"); ap.add_argument("--voice"); ap.add_argument("--allow-robotic", action="store_true")
    ap.add_argument("--piper-model", default=os.environ.get("VISUALIZE_PIPER_MODEL"))
    a = ap.parse_args()
    if not shutil.which("ffmpeg"): sys.exit("ffmpeg not found: the lesson will use the browser's voice instead.")
    eng = pick_engine(a.engine, a.piper_model)
    human = eng == "piper" or (eng == "say" and (a.voice or re.search(r"Premium|Enhanced", mac_voice() or "")))
    if not human and not a.allow_robotic:
        sys.exit(f"Best local voice here is {eng}, which sounds less natural than a good browser voice, so nothing was "
                 "baked: the lesson keeps using the browser's most natural voice. For a human narrator everywhere, install "
                 "Piper and pass --piper-model (or download a Premium voice on macOS), or rerun with --allow-robotic.")
    lines = lesson_lines(a.html)
    with tempfile.TemporaryDirectory() as tmp:
        clips = {str(i): encode_clip(w) for i, w in enumerate(make_clips(lines, eng, tmp, a.voice, a.piper_model))}
    p = pathlib.Path(a.html); src = p.read_text(encoding="utf-8")
    tag = re.compile(r'(<script type="application/json" id="narration">)(.*?)(</script>)', re.S)
    if not tag.search(src): sys.exit("narration tag not found: was this lesson built from lesson-template.html?")
    p.write_text(tag.sub(lambda m: m.group(1) + json.dumps(clips) + m.group(3), src, count=1), encoding="utf-8")
    kb = sum(len(c) for c in clips.values()) // 1024
    print(f"baked {len(clips)} narration clips with {eng} (+{kb} KB) into {p}")

if __name__ == "__main__":
    main()

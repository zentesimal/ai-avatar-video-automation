#!/usr/bin/env python3
"""Step 0: the measurable half of a reference-video analysis (the other half, what each shot shows, is done by
looking at the contact sheets). Only needs ffmpeg; faster-whisper is optional for the transcript.

  ref_analyze.py SOURCE OUTDIR [--scene 0.18] [--min-shot 0.8] [--srt subs.srt]
      SOURCE: a video file, or a URL (downloaded with yt-dlp, with auto subtitles when there are any)
      writes OUTDIR/ref.mp4 (if downloaded), shots.csv (one row per shot, timing + level + what is said,
      empty columns to fill by eye), sheets/sheet-NN.jpg (3 frames per shot, 8 shots per sheet),
      transcript.srt (when it can get one), audio.txt (loudness)
  ref_analyze.py stats OUTDIR
      after shots.csv is filled in: rhythm per kind of shot, camera alternation, screen time, block lengths,
      and OUTDIR/baseline.json for the later steps (script structure, cut list, sound map)
"""
import csv, glob, json, os, re, subprocess, sys

FONTS = ["/System/Library/Fonts/Supplemental/Arial.ttf", "/System/Library/Fonts/Helvetica.ttc",
         "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]
FILL = ["kind", "block", "framing", "expression", "gesture", "on_screen_text", "sound_effect"]
# shots.csv files made before the columns were renamed to English
OLD = {"plano": "shot", "inicio": "start", "fin": "end", "duracion_s": "duration_s", "nivel_db": "level_db", "tipo": "kind",
       "bloque": "block", "encuadre": "framing", "expresion": "expression", "gesto": "gesture",
       "texto_en_pantalla": "on_screen_text", "efecto_sonido": "sound_effect", "lo_que_dice": "said"}


def sh(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def ts(t):
    return f"{int(t // 60)}:{t % 60:04.1f}"


def duration(f):
    return float(sh(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]).stdout)


def fetch(src, out):
    if os.path.exists(src):
        return src, None
    if not re.match(r"https?://", src):
        sys.exit(f"not a file or URL: {src}")
    dst = f"{out}/ref.mp4"
    if not os.path.exists(dst):
        r = sh(["yt-dlp", "-f", "bv*[height<=1080][ext=mp4]+ba[ext=m4a]/b[ext=mp4]/b", "--merge-output-format", "mp4",
                "--write-auto-subs", "--write-subs", "--sub-langs", "en.*,es.*", "--convert-subs", "srt",
                "-o", f"{out}/ref.%(ext)s", src])
        if r.returncode:
            sys.exit("yt-dlp failed:\n" + r.stderr[-1500:])
    subs = sorted(glob.glob(f"{out}/ref*.srt"))
    return dst, subs[0] if subs else None


def cuts(f, thr, min_shot, dur):
    r = sh(["ffmpeg", "-nostdin", "-i", f, "-an", "-vf", f"scale=320:-2,select='gt(scene,{thr})',showinfo", "-f", "null", "-"])
    pts = [float(m) for m in re.findall(r"pts_time:([\d.]+)", r.stderr)]
    out = [0.0]
    for p in pts:
        if p - out[-1] >= min_shot:
            out.append(p)
    return list(zip(out, out[1:] + [dur]))


def srt_cues(path):
    if not path or not os.path.exists(path):
        return []
    t = lambda s: sum(float(x) * k for x, k in zip(s.replace(",", ".").split(":"), (3600, 60, 1)))
    cues = []
    for blk in open(path, encoding="utf-8", errors="ignore").read().split("\n\n"):
        lines = [l for l in blk.strip().splitlines() if l.strip()]
        for i, l in enumerate(lines):
            if "-->" in l:
                a, b = l.split("-->")
                txt = re.sub(r"<[^>]+>", "", " ".join(lines[i + 1:])).strip()
                if txt and (not cues or txt != cues[-1][2]):
                    cues.append((t(a.strip().split()[0]), t(b.strip().split()[0]), txt))
    return cues



def pcm16k(f):
    """The audio as 16 kHz mono floats, decoded by ffmpeg (faster-whisper's own decoder breaks with some PyAV versions)."""
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", f, "-vn", "-ac", "1", "-ar", "16000", "-f", "s16le", "-"],
                         capture_output=True).stdout
    return np.frombuffer(raw, dtype="<i2").astype(np.float32) / 32768.0


def whisper(f, out):
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        venv = os.path.expanduser("~/.venvs/whisper/bin/python")  # the skill's whisper environment (Python 3.13)
        if os.path.exists(venv) and sys.executable != venv:
            print(f"  no transcript: faster-whisper is in {venv}; run this script with that Python to get one", file=sys.stderr)
        return None
    model = WhisperModel(os.environ.get("WHISPER_MODEL", "small"), device="auto", compute_type="int8")
    segs, _ = model.transcribe(pcm16k(f), vad_filter=True, condition_on_previous_text=False)
    path, n = f"{out}/transcript.srt", 0
    st = lambda x: f"{int(x // 3600):02d}:{int(x % 3600 // 60):02d}:{int(x % 60):02d},{int(x % 1 * 1000):03d}"
    with open(path, "w") as w:
        for s in segs:
            n += 1
            w.write(f"{n}\n{st(s.start)} --> {st(s.end)}\n{s.text.strip()}\n\n")
    return path


def level(f, a, b):
    r = sh(["ffmpeg", "-nostdin", "-ss", f"{a:.2f}", "-t", f"{max(b - a, 0.1):.2f}", "-i", f, "-vn", "-af", "volumedetect", "-f", "null", "-"])
    m = re.search(r"mean_volume: (-?[\d.]+)", r.stderr)
    return float(m.group(1)) if m else ""


def sheets(f, shots, out):
    os.makedirs(f"{out}/sheets", exist_ok=True)
    font = next((p for p in FONTS if os.path.exists(p)), None)
    tmp = f"{out}/sheets/_tmp"; os.makedirs(tmp, exist_ok=True)
    rows = []
    for i, (a, b) in enumerate(shots, 1):
        frames = []
        for k, q in enumerate((0.15, 0.5, 0.85)):
            p = f"{tmp}/{i:03d}-{k}.jpg"
            vf = "scale=360:202"
            if k == 0 and font:
                vf += f",drawbox=x=0:y=0:w=360:h=26:color=black@0.7:t=fill,drawtext=fontfile={font}:fontsize=17:fontcolor=white:x=6:y=5:text='#{i}  {ts(a).replace(':', '\\:')}  ({b - a:.1f} s)'"
            sh(["ffmpeg", "-nostdin", "-v", "error", "-y", "-ss", f"{a + (b - a) * q:.2f}", "-i", f, "-frames:v", "1", "-vf", vf, p])
            frames.append(p)
        row = f"{tmp}/row-{i:03d}.jpg"
        sh(["ffmpeg", "-v", "error", "-y", *sum((["-i", x] for x in frames), []), "-filter_complex", "hstack=inputs=3", row])
        rows.append(row)
    for n in range(0, len(rows), 8):
        grp = rows[n:n + 8]
        dst = f"{out}/sheets/sheet-{n // 8 + 1:02d}.jpg"
        if len(grp) == 1:
            sh(["cp", grp[0], dst])
        else:
            sh(["ffmpeg", "-v", "error", "-y", *sum((["-i", x] for x in grp), []), "-filter_complex", f"vstack=inputs={len(grp)}", "-q:v", "3", dst])
    sh(["rm", "-rf", tmp])
    return sorted(glob.glob(f"{out}/sheets/sheet-*.jpg"))


def analyze(src, out, thr, min_shot, srt):
    os.makedirs(out, exist_ok=True)
    f, auto_srt = fetch(src, out)
    dur = duration(f)
    shots = cuts(f, thr, min_shot, dur)
    srt = srt or auto_srt or whisper(f, out)
    if srt and os.path.abspath(srt) != os.path.abspath(f"{out}/transcript.srt"):
        sh(["cp", srt, f"{out}/transcript.srt"])
    cues = srt_cues(srt)
    with open(f"{out}/shots.csv", "w", newline="") as w:
        cw = csv.writer(w)
        cw.writerow(["shot", "start", "end", "duration_s", "level_db", *FILL, "said"])
        for i, (a, b) in enumerate(shots, 1):
            said = " ".join(c[2] for c in cues if c[0] < b - 0.2 and c[1] > a + 0.2)
            cw.writerow([i, ts(a), ts(b), f"{b - a:.1f}", level(f, a, b), *[""] * len(FILL), said])
    ebu = sh(["ffmpeg", "-nostdin", "-i", f, "-vn", "-af", "ebur128", "-f", "null", "-"]).stderr
    m = re.search(r"Integrated loudness:\s+I:\s+(-?[\d.]+) LUFS.*?LRA:\s+([\d.]+) LU", ebu, re.S)
    open(f"{out}/audio.txt", "w").write(f"integrated {m.group(1)} LUFS, range {m.group(2)} LU\n" if m else "loudness: n/a\n")
    sh_list = sheets(f, shots, out)
    lens = [b - a for a, b in shots]
    print(f"{f}: {ts(dur)}, {len(shots)} shots (scene > {thr}), a cut every {dur / len(shots):.1f} s on average, "
          f"shortest {min(lens):.1f} s, longest {max(lens):.1f} s")
    print(f"transcript: {'yes' if cues else 'NO (pass --srt, or pip install faster-whisper)'} · sheets: {len(sh_list)} in {out}/sheets")
    print(f"next: look at every sheet and fill {', '.join(FILL)} in shots.csv, then: ref_analyze.py stats {out}")


def sec(t):
    m, s = t.split(":"); return int(m) * 60 + float(s)


def stats(out):
    rows = [{OLD.get(k, k): v for k, v in r.items()} for r in csv.DictReader(open(f"{out}/shots.csv"))]
    empty = [r["shot"] for r in rows if not r["kind"].strip()]
    if empty:
        sys.exit(f"fill 'kind' first (A, B, SCREEN, GRAPHIC, CHAPTER, BROLL, ...); empty in shots {', '.join(empty[:15])}")
    total = sum(float(r["duration_s"]) for r in rows)
    kinds = {}
    for r in rows:
        kinds.setdefault(r["kind"].strip(), []).append(float(r["duration_s"]))
    print(f"{len(rows)} shots, {ts(total)}, a cut every {total / len(rows):.1f} s\n\n| Kind | Shots | Time | % | Average | Min | Max |\n|---|---|---|---|---|---|---|")
    for k, v in sorted(kinds.items(), key=lambda x: -sum(x[1])):
        print(f"| {k} | {len(v)} | {ts(sum(v))} | {100 * sum(v) / total:.0f} % | {sum(v) / len(v):.1f} s | {min(v):.1f} s | {max(v):.1f} s |")
    tp = [r["kind"].strip() for r in rows]
    same = sum(1 for x, y in zip(tp, tp[1:]) if x == y and x in ("A", "B"))
    cams = [x for x in tp if x in ("A", "B")]
    across = sum(1 for x, y in zip(cams, cams[1:]) if x == y) - same
    print(f"\nsame camera twice in a row: {same} · same camera on both sides of a screen or graphic: {across} (of {max(len(cams) - 1, 0)} camera returns)")
    blocks, cur = [], None
    for r in rows:
        b = r["block"].strip() or (cur["name"] if cur else "no block")
        if not cur or b != cur["name"]:
            cur = {"name": b, "start": sec(r["start"]), "end": sec(r["end"]), "shots": 0}; blocks.append(cur)
        cur["end"] = sec(r["end"]); cur["shots"] += 1
    print("\n| Block | Time | Length | % | Shots | Average cut |\n|---|---|---|---|---|---|")
    for b in blocks:
        d = b["end"] - b["start"]
        print(f"| {b['name']} | {ts(b['start'])} to {ts(b['end'])} | {d:.0f} s | {100 * d / total:.0f} % | {b['shots']} | {d / b['shots']:.1f} s |")
    sfx = [(r["start"], r["sound_effect"]) for r in rows if r["sound_effect"].strip()]
    base = {"duration_s": round(total, 1), "shots": len(rows), "avg_cut_s": round(total / len(rows), 1),
            "kinds": {k: {"shots": len(v), "share": round(sum(v) / total, 3), "avg_s": round(sum(v) / len(v), 1)} for k, v in kinds.items()},
            "same_camera_back_to_back": same,
            "blocks": [{"name": b["name"], "share": round((b["end"] - b["start"]) / total, 3), "shots": b["shots"],
                        "avg_cut_s": round((b["end"] - b["start"]) / b["shots"], 1)} for b in blocks],
            "sfx": [{"at": a, "what": e} for a, e in sfx],
            "audio": open(f"{out}/audio.txt").read().strip() if os.path.exists(f"{out}/audio.txt") else ""}
    json.dump(base, open(f"{out}/baseline.json", "w"), indent=2, ensure_ascii=False)
    print(f"\n{out}/baseline.json written")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["stats"] and len(a) == 2:
        stats(a[1])
    elif len(a) >= 2:
        opt = lambda k, d: type(d)(a[a.index(k) + 1]) if k in a else d
        analyze(a[0], a[1], opt("--scene", 0.18), opt("--min-shot", 0.8), opt("--srt", ""))
    else:
        sys.exit(__doc__)

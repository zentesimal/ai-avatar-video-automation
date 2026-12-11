#!/usr/bin/env python3
"""Vertical shorts (1080x1920) from video 3, same content as the long video:
the v3 graphics on top (rendered without cameras from gfx/), me talking below (one camera at a time,
switching A/B exactly where the v3 edit cuts), word-by-word captions in between. When v3 shows no graphic, the top shows the short's title.

  1. graphics layer:  cd ../mockup && GRAPHICS_ONLY=1 INDEX_OUT=$PWD/../shorts/gfx/index.html python3 gen.py
                      cd ../shorts/gfx && hyperframes render -f 25 -q delivery --start A --end B -o renders/segN.mp4
     (gfx/ needs real copies of compositions/ and the small assets: the renderer refuses files outside the project)
  2. python3 make_shorts.py [short_id ...]     (no args: all; needs numpy)
"""
import json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
VID = os.path.dirname(HERE)
CAM_A = f"{VID}/avatar/completo-camA-claro-1080p.mp4"   # front
CAM_B = f"{VID}/avatar/completo-camB-claro-1080p.mp4"   # three-quarter
VOICE = f"{VID}/mockup/assets/voz.wav"
MUSIC = f"{VID}/mockup/assets/bgm/lofi-long.wav"
TS = f"{VID}/voz-heygen-palmer-v3-timestamps.json"
SCRIPT = f"{VID}/guion-heygen-v3.txt"
GFX_INDEX = f"{HERE}/gfx/index.html"
EDIT_INDEX = f"{VID}/mockup/index.html"     # full v3 edit: its camera clips give the A/B cut list
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

# segments: (source start, source end, graphics render of that range)
SHORTS = {
    "short1-ai-never-reads-it": dict(
        label="AI search", title="Why AI never reads<br><em>your page</em>",
        segs=[(0.22, 18.05, "seg1"), (28.92, 56.05, "seg2")]),
    "short2-not-the-writing": dict(
        label="AI blogging", title="Writing isn't<br>the <em>hard part</em>",
        segs=[(63.78, 74.35, "seg3"), (112.96, 141.20, "seg4")]),
    "short3-self-healing-blog": dict(
        label="Autopilot blog", title="A blog that<br><em>fixes itself</em>",
        segs=[(151.55, 179.00, "seg5"), (185.51, 189.20, "seg6")]),
}

W, H = 1080, 1920
HOOK = "A blog that <em>writes itself</em>"   # fixed banner on every short: what this is about, for whoever is scrolling
HOOK_SECS = 3.0                       # big thumbnail-style hook card over the whole top for the first seconds
YELLOW = "#FFD60A"                    # thumbnail yellow
HOOK_Y, HOOK_H = 44, 120
GY, GW, GH = 190, 1080, 740          # graphics band; each v3 graphic is cropped to its content and zoomed in
CAP_Y = 1012                          # caption centre line
FX, FY, FW, FH = 24, 1084, 1032, 802  # presenter panel (one camera)
CROP = {"A": (1240, 963, 320, 0),      # (w, h, x, y) on the 1920x1080 cameras, aspect FW:FH
        "B": (1386, 1077, 227, 0)}      # B is framed tighter in the source, so it takes a wider crop
GFX_BG = "0x141416"


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.exit(r.stderr[-2000:])


def words_with_punct():
    norm = lambda s: re.sub(r"[^a-z0-9']", "", s.lower().replace("’", "'"))
    toks = [t for t in open(SCRIPT).read().replace("[pause]", " ").split() if norm(t)]
    ts = [w for w in json.load(open(TS)) if norm(w["text"])]
    out, i = [], 0
    for t in toks:
        j = i
        while j < min(i + 4, len(ts)) and norm(ts[j]["text"]) != norm(t):
            j += 1
        if j < len(ts) and norm(ts[j]["text"]) == norm(t):
            i = j
        if i >= len(ts):
            break
        out.append((t, ts[i]["start_time"], ts[i]["end_time"])); i += 1
    return out


def hosts():
    h = open(GFX_INDEX).read()
    pat = r'<div id="([^"]+)" data-composition-id="[^"]+" data-composition-src="[^"]+" data-start="([\d.]+)" data-duration="([\d.]+)" data-track-index="\d+" data-track-kind="(\w+)"'
    return [(float(s), float(s) + float(d), k) for _, s, d, k in re.findall(pat, h)]


def cam_cuts():
    """[(start, end, 'A'|'B')] from the v3 edit; chapter/full shots (no camera) keep the camera before them"""
    h = open(EDIT_INDEX).read()
    cl = sorted((float(st), float(st) + float(d), c.upper()) for c, st, d in
                re.findall(r'class="clip (?:cam|pip)" src="assets/cams/cam-(a|b)\.mp4"[^>]*data-start="([\d.]+)" data-duration="([\d.]+)"', h))
    out = []
    for i, (st, en, c) in enumerate(cl):
        out.append((st, cl[i + 1][0] if i + 1 < len(cl) else 1e9, c))
    return out


def cam_pieces(a, b, cuts):
    """camera pieces inside source range [a, b], relative to a"""
    out = []
    for st, en, c in cuts:
        s0, e0 = max(st, a), min(en, b)
        if e0 - s0 > 0.01:
            out.append((s0 - a, e0 - a, c))
    if not out or out[0][0] > 0.01:
        out.insert(0, (0.0, out[0][0] if out else b - a, "A"))
    return out


def to_short(segs, intervals):
    """map source-time intervals into short time"""
    out, off = [], 0.0
    for a, b, _ in segs:
        for s, e in intervals:
            if e > a and s < b:
                out.append((max(s, a) - a + off, min(e, b) - a + off))
        off += b - a
    return out, off


def ass_time(t):
    cs = int(round(max(t, 0) * 100))
    return f"{cs // 360000}:{cs // 6000 % 60:02d}:{cs // 100 % 60:02d}.{cs % 100:02d}"


def captions(words, segs, mute, path):
    mapped, off = [], 0.0
    for a, b, _ in segs:
        for t, s, e in words:
            if s >= a and e <= b + 0.05:
                mapped.append((t, s - a + off, e - a + off))
        off += b - a
    # v3 already shows big captions there: don't double them
    mapped = [w for w in mapped if not any(s - 0.1 <= w[1] <= e for s, e in mute)]
    cues, cur = [], []
    for k, w in enumerate(mapped):
        cur.append(w)
        nxt = mapped[k + 1] if k + 1 < len(mapped) else None
        txt = " ".join(x[0] for x in cur)
        if nxt is None or re.search(r"[.?!,:]$", w[0]) or w[0].endswith("...") or len(cur) >= 3 \
                or len(txt) + 1 + len(nxt[0]) > 20 or nxt[1] - w[2] > 0.35:
            cues.append(cur); cur = []
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,InterZ,78,&H00EAEFF4,&H00EAEFF4,&H00161414,&H80000000,0,0,0,0,100,100,0,0,1,5,0,5,40,40,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    clean = lambda s: s.strip('"').replace("...", "…")
    lines = []
    for n, c in enumerate(cues):
        end = c[-1][2] + 0.25
        if n + 1 < len(cues):
            end = min(end, cues[n + 1][0][1])
        for i, w in enumerate(c):
            en = c[i + 1][1] if i + 1 < len(c) else end
            parts = [(r"{\c&H4BB8F2&}" + clean(x[0]) + r"{\c&H00EAEFF4&}") if j == i else clean(x[0]) for j, x in enumerate(c)]
            lines.append(f"Dialogue: 0,{ass_time(w[1])},{ass_time(en)},Cap,,0,0,0,,{{\\pos({W // 2},{CAP_Y})}}{' '.join(parts)}")
    open(path, "w").write(head + "\n".join(lines) + "\n")


def shot(html, w, h, path):
    hp = path.replace(".png", ".html")
    open(hp, "w").write(html)
    run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--window-size={w},{h}", f"--screenshot={path}", f"file://{hp}"])
    os.remove(hp)


FONTS = "@font-face{font-family:I;src:url(../mockup/assets/fonts/Inter.woff2)}@font-face{font-family:F;src:url(../mockup/assets/fonts/Fraunces.woff2)}@font-face{font-family:Th;src:local(\"Futura-CondensedExtraBold\")}"


def frame(f, t):
    import numpy as np
    b = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", f, "-frames:v", "1", "-vf",
                        "scale=480:270,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
    return np.frombuffer(b, np.uint8).reshape(270, 480)


def content_rect(f, a, b):
    """bounding box of everything drawn between a and b (union over samples), grown to the band's aspect"""
    import numpy as np
    m = np.zeros((270, 480), bool)
    for k in range(6):
        m |= frame(f, a + (b - a) * (0.15 + 0.8 * k / 5)) > 45
    if not m.any():
        return (1920, 1080, 0, 0)
    ys, xs = np.where(m)
    x1, x2, y1, y2 = xs.min() * 4 - 50, xs.max() * 4 + 54, ys.min() * 4 - 50, ys.max() * 4 + 54
    w, h = max(x2 - x1, 640), max(y2 - y1, 640 * GH / GW)
    asp = GW / GH
    if w / h < asp:
        w = h * asp
    else:
        h = w / asp
    cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
    w, h = min(w, 1920), min(h, 1080)
    x, y = min(max(cx - w / 2, 0), 1920 - w), min(max(cy - h / 2, 0), 1080 - h)
    ev = lambda v: int(v) // 2 * 2
    return (ev(w), ev(h), ev(x), ev(y))


def background(path):
    shot(f"""<!DOCTYPE html><html><head><style>{FONTS}
html,body{{margin:0;width:{W}px;height:{H}px;overflow:hidden;background:radial-gradient(circle at 100% 0%,rgba(226,114,91,.22),transparent 45%),#0E0E10}}
.h{{position:absolute;top:{HOOK_Y}px;left:0;width:{W}px;height:{HOOK_H}px;display:flex;align-items:center;justify-content:center;font:72px Th;text-transform:uppercase;color:#fff;white-space:nowrap;text-shadow:0 5px 0 rgba(0,0,0,.5)}}
.h em{{font-style:normal;background:{YELLOW};color:#111;padding:4px 20px 0;margin-left:18px;transform:skew(-6deg);display:inline-block;text-shadow:none;box-shadow:0 6px 0 rgba(0,0,0,.45)}}
.f{{position:absolute;top:{FY - 4}px;left:{FX - 4}px;width:{FW + 8}px;height:{FH + 8}px;background:#E2725B;border-radius:20px}}
</style></head><body><div class="h">{HOOK}</div><div class="f"></div></body></html>""", W, H, path)


def hook_card(path):
    shot(f"""<!DOCTYPE html><html><head><style>{FONTS}
html,body{{margin:0;width:{W}px;height:{GY + GH}px;overflow:hidden;background:radial-gradient(circle at 50% 30%,#1d3354,#0b1220 70%);font-family:Th;color:#fff;text-transform:uppercase}}
.w{{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;transform:rotate(-2deg)}}
.l1{{font-size:150px;line-height:1;text-shadow:0 8px 0 rgba(0,0,0,.5)}}
.l2{{font-size:150px;line-height:1;white-space:nowrap;color:#111;background:{YELLOW};padding:10px 34px 0;margin:18px 0;transform:skew(-6deg);box-shadow:0 10px 0 rgba(0,0,0,.45)}}
.l3{{font-size:84px;line-height:1.1;margin-top:18px;text-shadow:0 6px 0 rgba(0,0,0,.5)}}
.l3 b{{color:{YELLOW};border-bottom:8px solid {YELLOW}}}
</style></head><body><div class="w"><div class="l1">A blog that</div><div class="l2">writes itself</div><div class="l3">(and <b>fixes</b> itself)</div></div></body></html>""", W, GY + GH, path)


def title_card(label, title, path):
    shot(f"""<!DOCTYPE html><html><head><style>{FONTS}
html,body{{margin:0;width:{GW}px;height:{GH}px;overflow:hidden;background:radial-gradient(circle at 100% 0%,rgba(226,114,91,.24),transparent 55%),#141416;display:flex;flex-direction:column;justify-content:center;padding:0 80px;box-sizing:border-box;color:#F4EFEA}}
.l{{align-self:flex-start;font:600 26px I;letter-spacing:.12em;text-transform:uppercase;color:#F2B84B;border:2px solid #F2B84B;border-radius:40px;padding:8px 20px}}
h1{{font:700 86px/1.05 F;margin:26px 0 0}}h1 em{{font-style:normal;background:#E2725B;color:#2B110B;border-radius:14px;padding:0 14px}}
</style></head><body><span class="l">{label}</span><h1>{title}</h1></body></html>""", GW, GH, path)


def build(sid, cfg, words, hs, cuts):
    out, ass = f"{HERE}/{sid}.mp4", f"{HERE}/{sid}.ass"
    bg, tc = f"{HERE}/{sid}-bg.png", f"{HERE}/{sid}-title.png"
    hk = f"{HERE}/{sid}-hook.png"
    background(bg); title_card(cfg["label"], cfg["title"], tc); hook_card(hk)
    segs = cfg["segs"]
    busy, dur = to_short(segs, [(s, e) for s, e, k in hs])
    capbusy, _ = to_short(segs, [(s, e) for s, e, k in hs if k == "captions"])
    captions(words, segs, capbusy, ass)
    # title shows wherever no v3 graphic is on screen
    busy.sort(); gaps, t = [], 0.0
    for s, e in busy:
        if s - t > 0.05:
            gaps.append((t, s))
        t = max(t, e)
    if dur - t > 0.05:
        gaps.append((t, dur))
    title_on = "+".join(f"between(t,{a:.3f},{b:.3f})" for a, b in gaps) or "0"

    # graphics of this short in one file, then one crop per stretch (each v3 graphic zoomed on its content)
    gcat = f"{HERE}/{sid}-gfx.mp4"
    gin, gfc = [], []
    for k, (a, b, g) in enumerate(segs):
        gin += ["-i", f"{HERE}/gfx/renders/{g}.mp4"]
        gfc.append(f"[{k}:v]trim=duration={b - a:.3f},setpts=PTS-STARTPTS,fps=25[gv{k}];[{k}:a]atrim=duration={b - a:.3f},asetpts=PTS-STARTPTS,aformat=sample_rates=48000:channel_layouts=stereo,apad=whole_dur={b - a:.3f}[ga{k}]")
    n0 = len(segs)
    gfc.append("".join(f"[gv{k}][ga{k}]" for k in range(n0)) + f"concat=n={n0}:v=1:a=1[gv][ga]")
    run(["ffmpeg", "-y", "-v", "error", *gin, "-filter_complex", ";".join(gfc), "-map", "[gv]", "-map", "[ga]",
         "-c:v", "libx264", "-crf", "12", "-preset", "fast", "-c:a", "pcm_s16le", gcat.replace(".mp4", ".mov")])
    gcat = gcat.replace(".mp4", ".mov")
    pieces = []
    for s0, e0 in sorted(busy):                     # merge overlapping graphics
        if pieces and s0 < pieces[-1][1] - 0.05:
            pieces[-1][1] = max(pieces[-1][1], e0)
        else:
            pieces.append([s0, e0])
    pieces = [(a, b, content_rect(gcat, a, b)) for a, b in pieces] + [(a, b, (1920, 1080, 0, 0)) for a, b in gaps]
    pieces.sort()
    pieces = [(a, pieces[i + 1][0] if i + 1 < len(pieces) else dur, r) for i, (a, b, r) in enumerate(pieces)]
    pieces[0] = (0.0, pieces[0][1], pieces[0][2])

    inp = ["-loop", "1", "-i", bg, "-loop", "1", "-i", tc, "-i", gcat]
    fc, n = [], len(segs)
    for a, b, g in segs:
        d = f"{b - a}"
        inp += ["-ss", f"{a}", "-t", d, "-i", CAM_B,
                "-ss", f"{a}", "-t", d, "-i", CAM_A, "-ss", f"{a}", "-t", d, "-i", VOICE]
    inp += ["-t", f"{dur}", "-i", MUSIC, "-loop", "1", "-t", f"{HOOK_SECS}", "-i", hk]
    for k, (a, b, _) in enumerate(segs):
        cb, ca, v = 3 + 3 * k, 4 + 3 * k, 5 + 3 * k
        L = b - a
        cp = cam_pieces(a, b, cuts)
        src = {"B": cb, "A": ca}
        for c in "AB":
            mine = [i for i, p in enumerate(cp) if p[2] == c]
            if mine:
                fc.append(f"[{src[c]}:v]split={len(mine)}" + "".join(f"[{c}{k}_{i}]" for i in mine))
            else:
                fc.append(f"[{src[c]}:v]nullsink")
        for i, (p0, p1, c) in enumerate(cp):
            w_, h_, x_, y_ = CROP[c]
            fc.append(f"[{c}{k}_{i}]trim=start={p0:.3f}:end={p1:.3f},setpts=PTS-STARTPTS,crop={w_}:{h_}:{x_}:{y_},scale={FW}:{FH},setsar=1,fps=25[p{k}_{i}]")
        fc.append("".join(f"[p{k}_{i}]" for i in range(len(cp))) + f"concat=n={len(cp)}:v=1:a=0[c{k}]")
        fc.append(f"[{v}:a]aformat=sample_rates=48000:channel_layouts=stereo,afade=t=in:d=0.02,afade=t=out:st={L - 0.04:.3f}:d=0.04[v{k}]")
    np_ = len(pieces)
    fc.append(f"[2:v]split={np_}" + "".join(f"[gs{i}]" for i in range(np_)))
    for i, (a, b, (cw, ch, cx, cy)) in enumerate(pieces):
        fc.append(f"[gs{i}]trim=start={a:.3f}:end={b:.3f},setpts=PTS-STARTPTS,crop={cw}:{ch}:{cx}:{cy},"
                  f"scale={GW}:{GH}:force_original_aspect_ratio=decrease,pad={GW}:{GH}:(ow-iw)/2:(oh-ih)/2:color={GFX_BG},setsar=1[gp{i}]")
    fc.append("".join(f"[gp{i}]" for i in range(np_)) + f"concat=n={np_}:v=1:a=0[gall]")
    fc.append(f"[2:a]aformat=sample_rates=48000:channel_layouts=stereo[xall]")
    for tag, kind in (("c", "v"), ("v", "a")):
        vv, aa = (1, 0) if kind == "v" else (0, 1)
        fc.append("".join(f"[{tag}{k}]" for k in range(n)) + f"concat=n={n}:v={vv}:a={aa}[{tag}all]")
    fc.append(f"[0:v]fps=25,setsar=1,trim=duration={dur:.3f}[bg];[1:v]fps=25,setsar=1[tc]")
    fc.append(f"[bg][gall]overlay=0:{GY}[o1];[o1][tc]overlay=0:{GY}:enable='{title_on}'[o2]")
    fc.append(f"[o2][call]overlay={FX}:{FY}[o3]")
    fc.append(f"[{4 + 3 * n}:v]fps=25,format=rgba,fade=t=out:st={HOOK_SECS - 0.25:.2f}:d=0.25:alpha=1,setsar=1[hk];[o3][hk]overlay=0:0:enable='lt(t,{HOOK_SECS})'[o4]")
    fc.append(f"[o4]ass={ass}:fontsdir={HERE}/fonts,format=yuv420p[vout]")
    m = 3 + 3 * n
    fc.append(f"[{m}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume=0.08,afade=t=in:d=0.5,afade=t=out:st={dur - 1.2:.2f}:d=1.2[mus]")
    fc.append("[vall][xall][mus]amix=inputs=3:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[au]")
    run(["ffmpeg", "-y", "-v", "error", *inp, "-filter_complex", ";".join(fc), "-map", "[vout]", "-map", "[au]",
         "-t", f"{dur:.3f}", "-c:v", "libx264", "-crf", "18", "-preset", "slow", "-profile:v", "high",
         "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out])
    os.remove(bg); os.remove(tc); os.remove(hk); os.remove(gcat)
    print(f"{out}  {dur:.1f} s  (title shown {sum(b - a for a, b in gaps):.1f} s)")


if __name__ == "__main__":
    words, hs, cuts = words_with_punct(), hosts(), cam_cuts()
    for sid in (sys.argv[1:] or SHORTS):
        build(sid, SHORTS[sid], words, hs, cuts)

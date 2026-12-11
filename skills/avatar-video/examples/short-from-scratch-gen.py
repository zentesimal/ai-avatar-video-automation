"""Worked example of a short planned from the start (route B in references/shorts.md), from the author's own short.
Short 1 "Videos like this, in minutes" (9:16, 38.34 s, English), draft 6: one idea per screen, grid held over lines 2-4, YouTube pick flowing into the build (5-7), avatar back for 8-10.
Storyboard approved by block: split screen hook (another avatar on top, me below; on line 1 the top turns into
Claude Code with "Video ready"), each B-roll shows one thing, cards replace each other instead of piling up.
Earlier drafts: gen-v4.py (draft 3/4), gen-v2.py, gen-v1.py. Run: python3 gen.py  (VIDEO_UNTIL=0 while the cameras are stills)
"""
import os, sys
sys.path.insert(0, os.path.expanduser(os.environ.get("AVATAR_VIDEO_SKILL", "~/.claude/skills/avatar-video") + "/scripts"))  
import hfvideo as V
from hfvideo import T, E, L0, CUT, IN, SCR_BG, TYPE_CSS

HERE = os.path.dirname(os.path.abspath(__file__))
SHORT = os.path.dirname(HERE)
V.setup(HERE, voice_ts=f"{SHORT}/voz-timestamps.json", script_md=f"{os.path.dirname(SHORT)}/guion-short1.md", dur=41.52, size=(1080, 1920))
W, H = 1080, 1920
FADE = 0.3   # crossfade length into and out of every B-roll

# Captions: centred, above the Shorts/Reels UI and clear of the right-hand buttons
V.CAP_CSS = (V.CAP_CSS.replace("left: 120px; bottom: 110px;", "left: 60px; right: 140px; text-align: center; bottom: 600px;")
             .replace("font-size: 76px", "font-size: 68px"))

# ---------- cut list ----------
V.shots([
    ("hook", 0, "full", None, "Split screen hook: another avatar on top, me below; on line 1 the top turns into Claude Code being typed in"),
    ("grid", CUT(L0(2)), "full", None, "Lines 2 to 4 over the same grid: videos made from one reference"),
    ("flow", CUT(L0(5)), "full", None, "Lines 5 to 7 in a single scene: pick a video, paste it into Claude, it gets built, short or long"),
    ("l8", CUT(L0(8)), "cam", "A", "The avatar comes back: this video was made this way"),
    ("l9", CUT(L0(9)), "cam", "A", "Open source, front camera"),
    ("l9b", CUT(T(9, "The")), "cam", "B", "Only the link line in 3/4"),
    ("l9c", CUT(T(9, "Copy")), "cam", "A", "Back to the front camera for copy and paste"),
    ("l10", CUT(L0(10)), "cam", "A", "Closing: tell me what video you want to make"),
])
V.punch([(CUT(T(9, "Copy")), CUT(L0(10)))])   # no punch-in on line 8: wide shot
S, shot_end, add, SFX = V.S, V.shot_end, V.add, V.SFX
pop = lambda t, why, f="pop-b.mp3", v=0.25: SFX.append((round(t - 0.04, 3), f, v, why))
at = lambda t, s: round(t - s, 3)

# ---------- shared pieces ----------
BASE_CSS = f"""
    .scr {{ {SCR_BG} }}
    .fx {{ position: absolute; inset: 0; overflow: hidden; }}
    .tg {{ position: absolute; padding: 14px 32px; border-radius: 100px; font-family: "Inter"; font-weight: 700; font-size: 42px; opacity: 0; white-space: nowrap; z-index: 5; }}
    .tg.a {{ background: var(--accent-2); color: var(--hl-text); }}
    .tg.b {{ background: var(--accent); color: var(--hl-text); }}
    .tg.c {{ background: rgba(20,20,22,0.88); color: var(--ink); border: 2px solid rgba(255,255,255,0.14); }}
    .lab {{ position: absolute; padding: 10px 24px; border-radius: 10px; background: rgba(0,0,0,0.6); font-family: "Inter"; font-weight: 700; font-size: 32px; letter-spacing: 0.08em; text-transform: uppercase; color: var(--accent-2); z-index: 4; }}
    .shade {{ position: absolute; left: 0; right: 0; bottom: 0; height: 900px; background: linear-gradient(to top, rgba(20,20,22,0.92), rgba(20,20,22,0)); z-index: 2; }}
"""
TINTS = ["#E2725B", "#4A7BD0", "#3E9E7A", "#9B6BD0", "#D09B3E", "#C04A6B", "#5BB0C8", "#8A9B3E"]
FACES = ["#F0C9A8", "#C68E6A", "#8D5B3C", "#E8B98F", "#B07A55", "#F3D2B5", "#6E4630", "#D9A47C"]

def tile(tid, k, x, y, w, h, likes="", face=None, extra=""):
    """A drawn short-video thumbnail of any size: caption bar, face, body, likes. Same layout every time (the 'format')."""
    f = round(w * 0.42)
    return (f'<div id="{tid}" style="position:absolute; left:{x}px; top:{y}px; width:{w}px; height:{h}px; overflow:hidden; {extra}'
            f'background: linear-gradient(160deg, {TINTS[k % 8]}77, #1C1C20 75%); border: 3px solid #141416">'
            f'<div style="position:absolute; left:9%; right:9%; top:{round(h * 0.1)}px; height:{round(h * 0.07)}px; border-radius:10px; background:var(--accent-2); opacity:0.85"></div>'
            f'<div style="position:absolute; left:{round((w - f) / 2)}px; top:{round(h * 0.3)}px; width:{f}px; height:{f}px; border-radius:50%; background:{face or FACES[k % 8]}"></div>'
            f'<div style="position:absolute; left:{round(w * 0.18)}px; right:{round(w * 0.18)}px; top:{round(h * 0.3 + f + 16)}px; bottom:0; border-radius:{round(w * 0.3)}px {round(w * 0.3)}px 0 0; background:rgba(244,239,234,0.16)"></div>'
            + (f'<div style="position:absolute; left:{round(w * 0.08)}px; bottom:{round(h * 0.05)}px; font-family:Inter; font-weight:800; font-size:{max(30, round(w * 0.1))}px; color:#FFFFFF; text-shadow:0 2px 10px rgba(0,0,0,0.6)">&#9654; {likes}</div>' if likes else "")
            + '</div>')

def cam_media(cam, s, e, style):
    """The avatar camera inside a scene: the video once it exists (same timing as the voice), else the still."""
    if os.path.exists(f"{HERE}/assets/cams/cam-{cam}.mp4") and float(os.environ.get("VIDEO_UNTIL", 99)) > 0:
        return f'<video id="cm-{cam}-{round(s*100)}" class="clip" src="assets/cams/cam-{cam}.mp4" muted playsinline data-start="0" data-duration="{round(e - s, 3)}" data-media-start="{round(s, 3)}" data-track-index="0" style="{style}"></video>'
    return f'<img src="assets/cams/cam-{cam}.jpg" alt="" style="{style}" />'

def video(vid, src, dur, style="width:100%; height:100%; object-fit:cover"):
    return f'<video id="{vid}" class="clip" src="{src}" muted playsinline data-start="0" data-duration="{round(dur, 3)}" data-track-index="0" style="{style}"></video>'
POP_IN = lambda sel, t: f'    tl.fromTo("{sel}", {{ opacity: 0, scale: 0.7 }}, {{ opacity: 1, scale: 1, duration: 0.28, ease: "back.out(1.7)" }}, {round(t, 3)});'
RISE = lambda sel, t: f'    tl.fromTo("{sel}", {{ opacity: 0, y: 40 }}, {{ opacity: 1, y: 0, duration: 0.35, ease: "power3.out" }}, {round(t, 3)});'
SHOW = lambda sel, t, d=0.25: f'    tl.to("{sel}", {{ opacity: 1, duration: {d} }}, {round(t, 3)});'
def counter(cid, values, t0, t1, style=""):
    """Number that counts up: stacked spans switched with tl.set (seek-safe)."""
    spans = "".join(f'<span id="{cid}-{k}" style="position:absolute; left:0; top:0; opacity:{1 if k == 0 else 0}">{v}</span>' for k, v in enumerate(values))
    step = (t1 - t0) / max(len(values) - 1, 1)
    js = [f'    tl.set("#{cid}-{k - 1}", {{ opacity: 0 }}, {round(t0 + step * k, 3)});\n    tl.set("#{cid}-{k}", {{ opacity: 1 }}, {round(t0 + step * k, 3)});' for k in range(1, len(values))]
    return f'<div style="position:relative; {style}">{spans}</div>', js

_n = [0]
def scene(cid, html, js, css="", why=""):
    """Full-bleed B-roll. Fades in over the previous shot and stays FADE s past its cut, fading out over the next,
    so every B-roll crossfades. Scenes alternate between two tracks because neighbours overlap."""
    s, e = S[cid], shot_end(cid)
    last = e >= V.DUR - 0.01
    e2 = e if last else round(e + FADE, 3)
    fx = [] if s == 0 else [f'    tl.fromTo("#{cid}-fx", {{ opacity: 0 }}, {{ opacity: 1, duration: {FADE}, ease: "power1.inOut" }}, 0);']
    if not last:
        fx.append(f'    tl.to("#{cid}-fx", {{ opacity: 0, duration: {FADE}, ease: "power1.inOut" }}, {round(e - s, 3)});')
    _n[0] += 1
    add(cid, s, e2, f'    <div id="{cid}-fx" class="fx"><div class="scr"></div>\n{html}\n    </div>', "\n".join(fx + js), BASE_CSS + css,
        track=2 if _n[0] % 2 else 6, why=why or cid)
    return s, e

def overlay(cid, start, end, html, js, css="", why=""):
    add(cid, start, end, html, "\n".join(js), BASE_CSS + css, track=3, why=why or cid)

# Progress bar: fills from the first frame to the end
add("prog", 0, V.DUR, '    <div style="position:absolute; left:0; top:0; width:1080px; height:12px; background:rgba(0,0,0,0.35)"></div><div id="pb" style="position:absolute; left:0; top:0; width:1080px; height:12px; background:var(--accent-2); transform-origin: 0 50%"></div>',
    f'    tl.fromTo("#pb", {{ scaleX: 0 }}, {{ scaleX: 1, duration: {round(V.DUR, 3)}, ease: "none" }}, 0);', track=4, pop=False)
DIV = '<div style="position:absolute; left:0; top:954px; width:1080px; height:12px; background:var(--accent); z-index:3"></div>'
def bottom_me(s, e, cam="a"):
    return ('<div style="position:absolute; left:0; top:960px; width:1080px; height:960px; overflow:hidden">'
            + cam_media(cam, s, e + FADE, "width:100%; height:100%; object-fit:cover; object-position:50% 35%") + '</div>' + DIV)

# Progress bar: fills from the first frame to the end
add("prog", 0, V.DUR, '    <div style="position:absolute; left:0; top:0; width:1080px; height:12px; background:rgba(0,0,0,0.35)"></div><div id="pb" style="position:absolute; left:0; top:0; width:1080px; height:12px; background:var(--accent-2); transform-origin: 0 50%"></div>',
    f'    tl.fromTo("#pb", {{ scaleX: 0 }}, {{ scaleX: 1, duration: {round(V.DUR, 3)}, ease: "none" }}, 0);', track=4, pop=False)
DIV = '<div style="position:absolute; left:0; top:954px; width:1080px; height:12px; background:var(--accent); z-index:3"></div>'
def bottom_me(s, e, cam="a"):
    return ('<div style="position:absolute; left:0; top:960px; width:1080px; height:960px; overflow:hidden">'
            + cam_media(cam, s, e + FADE, "width:100%; height:100%; object-fit:cover; object-position:50% 35%") + '</div>' + DIV)

HOOK_TOP = os.environ.get("HOOK_TOP", "front")   # top of the hook: "front" (Daylight studio clasic, approved) or "34"
HOOK_LEAD = 1.0   # the hook clips start with 1 s of silence before the voice
def hook_cam(vid, name, dur, pos):
    """Hook-only avatar clip (lines 0-1 plus buffer), shifted so its voice lines up with the edit."""
    if not os.path.exists(f"{HERE}/assets/cams/{name}.mp4"):
        return '<img src="assets/broll/standin.jpg" style="width:100%; height:100%; object-fit:cover" />'
    return (f'<video id="{vid}" class="clip" src="assets/cams/{name}.mp4" muted playsinline data-start="0" data-duration="{round(dur, 3)}" '
            f'data-media-start="{HOOK_LEAD}" data-track-index="0" style="width:100%; height:100%; object-fit:cover; object-position:{pos}"></video>')

# ================= 0-1. Split screen; on line 1 the top becomes Claude Code, typing a request =================
s, e = S["hook"], shot_end("hook")
t1 = at(CUT(L0(1)), s)
c1, c1js = V.typing("hk-k", "/avatar-video", t1 + 0.15, t1 + 0.55, s)
c2, c2js = V.typing("hk-p", "copy this video's format with my avatar", t1 + 0.6, t1 + 1.4, s)
tr = at(L0(2), s) - 0.85
steps = ["Analysing the reference...", "Writing the script...", "Editing the video..."]
st_t = [t1 + 1.5 + (tr - t1 - 1.5) * k / 3 for k in range(3)]
html = ('<div id="hk-av" style="position:absolute; left:0; top:0; width:1080px; height:954px; overflow:hidden">' + hook_cam("hk-top", f"hook-top-{HOOK_TOP}", e - s + FADE, "50% 30%" if HOOK_TOP == "34" else "50% 20%") + '</div>'
        '<div id="hk-cc" style="position:absolute; left:0; top:0; width:1080px; height:954px; background:#141416; opacity:0">'
        '<div style="position:absolute; left:60px; top:130px; font-family:Inter; font-weight:700; font-size:40px; color:#E2725B">Claude Code</div>'
        '<div style="position:absolute; left:60px; top:220px; width:960px; font-family:Menlo, monospace; font-size:46px; line-height:1.5; color:#D9D4CF">'
        f'<div class="typed"><span style="color:#E2725B">&gt; </span>{c1}</div>'
        f'<div class="typed" style="color:#F4EFEA">{c2}</div>'
        '<div style="position:relative; height:80px; margin-top:40px">'
        + "".join(f'<div id="hk-s{k}" style="position:absolute; left:0; top:0; opacity:0; color:#9A938D">&#9679; {t}</div>' for k, t in enumerate(steps))
        + '<div id="hk-ok" style="position:absolute; left:0; top:0; opacity:0; color:#F2B84B; font-weight:700; font-size:56px">&#10003; Video ready</div></div></div></div>'
        + '<div style="position:absolute; left:0; top:960px; width:1080px; height:960px; overflow:hidden">' + hook_cam("hk-bot", "hook-bottom-front", e - s + FADE, "50% 20%") + '</div>' + DIV)
js = [f'    tl.to("#hk-cc", {{ opacity: 1, duration: 0.3, ease: "power1.inOut" }}, {t1});'] + c1js + c2js
for k, t in enumerate(st_t):
    js.append(f'    tl.set("#hk-s{k}", {{ opacity: 1 }}, {round(t, 3)});')
    js.append(f'    tl.set("#hk-s{k}", {{ opacity: 0 }}, {round(st_t[k + 1] if k < 2 else tr, 3)});')
js.append(POP_IN("#hk-ok", tr))
scene("hook", html, js, TYPE_CSS, why="split screen and Claude Code")
pop(L0(2) - 0.85, "Video ready", "pop-a.mp3", 0.3)

# ================= 2-4. One grid for three lines: videos built on one reference =================
s, e = S["grid"], shot_end("grid")
likes = ["4.8M", "1.2M", "860K", "2.1M", "3.3M", "990K"]
def gtile(k):
    """A real short in the grid: one HeyGen stock avatar per tile, same format, different person and place."""
    src = f"assets/broll/grid/g{k}.mp4"
    if not os.path.exists(f"{HERE}/{src}"):
        return tile(f"gr-{k}", 1, (k % 2) * 540, (k // 2) * 640, 540, 640, likes[k], face=FACES[k], extra="opacity:0;")
    return (f'<div id="gr-{k}" style="position:absolute; left:{(k % 2) * 540}px; top:{(k // 2) * 640}px; width:540px; height:640px; overflow:hidden; opacity:0; border:3px solid #141416; box-sizing:border-box">'
            + video(f"gr-v{k}", src, e - s + FADE, "position:absolute; inset:0; width:100%; height:100%; object-fit:cover; object-position:50% 30%")
            + f'<div style="position:absolute; left:9%; right:9%; top:18px; height:30px; border-radius:8px; background:var(--accent-2); opacity:0.9"></div>'
            + f'<div style="position:absolute; left:43px; bottom:32px; font-family:Inter; font-weight:800; font-size:54px; color:#FFFFFF; text-shadow:0 2px 10px rgba(0,0,0,0.7)">&#9654; {likes[k]}</div></div>')
html = "".join(gtile(k) for k in range(6))
html += ('<div id="gr-me" style="position:absolute; left:540px; top:1280px; width:540px; height:640px; overflow:hidden; opacity:0; z-index:2">'
         '<img src="assets/cams/cam-a-wide.jpg" style="width:100%; height:100%; object-fit:cover" /></div>'
         '<div id="gr-hl" style="position:absolute; left:0; top:0; width:540px; height:640px; border:10px solid var(--accent-2); box-sizing:border-box; opacity:0; z-index:3"></div>'
         '<div id="gr-ml" style="position:absolute; left:540px; top:1280px; width:540px; height:640px; border:10px solid var(--accent); box-sizing:border-box; opacity:0; z-index:3"></div>'
         '<div id="gr-o" data-layout-allow-overlap class="tg a" style="left:150px; top:70px">Original</div>')
tc, tsx = at(T(3, "copy"), s), at(T(4, "scratch"), s)
js = [f'    tl.fromTo("#gr-{k}", {{ opacity: 0, scale: 1.06 }}, {{ opacity: 1, scale: 1, duration: 0.35, ease: "power2.out" }}, {round(0.1 + 0.12 * k, 3)});' for k in range(6)]
js.append(f'    tl.fromTo("#gr-all", {{ scale: 1 }}, {{ scale: 1.05, duration: {round(e - s + FADE, 3)}, ease: "none" }}, 0);')
js += [SHOW("#gr-hl", tc - 0.1, 0.2), POP_IN("#gr-o", tc)]
js += [f'    tl.fromTo("#gr-{k}", {{ scale: 1 }}, {{ scale: 1.04, duration: 0.15, yoyo: true, repeat: 1, ease: "power1.inOut" }}, {round(tc + 0.25 + 0.1 * k, 3)});' for k in range(1, 6)]
js += [f'    tl.to("#gr-me", {{ opacity: 1, duration: 0.35, ease: "power1.inOut" }}, {round(tsx - 0.2, 3)});', SHOW("#gr-ml", tsx - 0.2, 0.35)]
scene("grid", f'<div id="gr-all" style="position:absolute; inset:0; transform-origin:50% 40%">{html}</div>', js, why="one reference, many copies")
pop(T(3, "copy"), "Original"); pop(T(4, "scratch"), "your version")

# ================= 5-7. Pick a video, paste it into Claude, it gets built, short or long =================
s, e = S["flow"], shot_end("flow")
def thumb(tid, k, x, y, w, h, extra=""):
    f = round(h * 0.5)
    return (f'<div id="{tid}" style="position:absolute; left:{x}px; top:{y}px; width:{w}px; height:{h}px; border-radius:16px; overflow:hidden; {extra}'
            f'background: linear-gradient(160deg, {TINTS[k % 8]}AA, #1C1C20 80%)">'
            f'<div style="position:absolute; left:{round(w/2 - f/2)}px; top:{round(h*0.18)}px; width:{f}px; height:{f}px; border-radius:50%; background:{FACES[k % 8]}"></div>'
            f'<div style="position:absolute; left:{round(w*0.3)}px; right:{round(w*0.3)}px; top:{round(h*0.18 + f + 8)}px; bottom:0; border-radius:{round(w*0.2)}px {round(w*0.2)}px 0 0; background:rgba(244,239,234,0.16)"></div></div>')
q, qjs = V.typing("fl-q", "videos in my niche", 0.25, 0.95, s)
# our own videos as the results: video 3 (long) and two of its shorts
rows = [("I Built a Blog That Writes and Fixes Itself", "4.1M views", "res0.mp4", False),
        ("AI never reads page 2 of Google", "980K views", "res1.mp4", True),
        ("A blog that fixes its own posts", "640K views", "res2.mp4", True)]
def res_thumb(k, src, vertical):
    inner = (f'<div style="position:absolute; left:150px; top:0; width:140px; height:248px">{video(f"fl-v{k}", "assets/broll/" + src, e - s + FADE)}</div>'
             if vertical else video(f"fl-v{k}", "assets/broll/" + src, e - s + FADE))
    return (f'<div id="fl-t{k}" style="position:absolute; left:40px; top:{300 + 300 * k}px; width:440px; height:248px; border-radius:16px; overflow:hidden; background:#26262B">{inner}'
            + ('<div style="position:absolute; right:10px; bottom:10px; padding:2px 10px; border-radius:6px; background:rgba(0,0,0,0.75); font-family:Inter; font-weight:700; font-size:24px; color:#FFF">Shorts</div>' if vertical else '')
            + '</div>')
res = "".join(res_thumb(k, src, vert) +
              f'<div id="fl-r{k}" style="position:absolute; left:510px; top:{306 + 300 * k}px; width:530px">'
              f'<div style="font-family:Inter; font-weight:700; font-size:38px; line-height:1.2; color:var(--ink)">{t}</div>'
              f'<div style="margin-top:16px; font-family:Inter; font-weight:700; font-size:34px; color:{"var(--accent-2)" if k == 0 else "var(--ink-muted)"}">{v}</div></div>'
              for k, (t, v, src, vert) in enumerate(rows))
tn, tp = at(T(5, "niche"), s), at(T(5, "paste"), s)
p, pjs = V.typing("fl-pk", "Make me a video like this one", tp + 0.35, tp + 1.05, s)
t7, tsh, tlo = at(CUT(L0(7)), s), at(T(7, "Shorts"), s), at(T(7, "long"), s)
html = ('<div id="fl-a" style="position:absolute; inset:0">'
        '<div style="position:absolute; left:40px; top:150px; width:1000px; height:96px; border-radius:48px; background:rgba(244,239,234,0.1); border:2px solid rgba(244,239,234,0.18); font-family:Inter; font-size:42px; color:var(--ink); line-height:96px; padding-left:40px; box-sizing:border-box">'
        f'<span class="typed">{q}</span></div>' + res +
        '<div id="fl-hl" style="position:absolute; left:28px; top:288px; width:1024px; height:272px; border-radius:22px; border:6px solid var(--accent-2); box-sizing:border-box; opacity:0"></div>'
        '<div id="fl-cur" style="position:absolute; left:700px; top:1150px; width:60px; height:60px; opacity:0; z-index:5" data-layout-allow-overlap><div style="width:0; height:0; border-left:26px solid transparent; border-right:26px solid transparent; border-bottom:52px solid #F4EFEA; transform:rotate(-30deg)"></div></div>'
        '</div>'
        '<div id="fl-b" style="position:absolute; left:60px; top:820px; width:960px; padding:30px 36px; box-sizing:border-box; border-radius:24px; background:rgba(20,20,22,0.96); border:3px solid var(--accent); font-family:Menlo, monospace; font-size:42px; color:var(--ink); opacity:0; z-index:4">'
        f'<div class="typed"><span style="color:#E2725B">&gt; </span>{p}</div></div>'
        # line 6: one checklist on one screen, ticked step by step
        + '<div id="fl-ck" style="position:absolute; left:100px; top:250px; width:880px; padding:36px 50px; box-sizing:border-box; border-radius:28px; background:rgba(20,20,22,0.92); border:2px solid rgba(244,239,234,0.14); opacity:0">'
        '<div style="font-family:Menlo, monospace; font-size:34px; color:#E2725B; margin-bottom:18px">/avatar-video</div>'
        + "".join(f'<div style="display:flex; align-items:center; gap:34px; height:120px"><div style="position:relative; width:64px; height:64px">'
                  f'<div style="position:absolute; inset:0; border-radius:50%; border:5px solid rgba(244,239,234,0.3); box-sizing:border-box"></div>'
                  f'<div id="fl-c{k}" style="position:absolute; inset:0; border-radius:50%; background:var(--accent-2); color:#1C1C20; font-family:Inter; font-weight:800; font-size:40px; line-height:64px; text-align:center; opacity:0">&#10003;</div></div>'
                  f'<div id="fl-n{k}" style="font-family:Inter; font-weight:700; font-size:60px; color:rgba(244,239,234,0.45)">{t}</div></div>' for k, t in enumerate(["Script", "Voice", "Avatar", "Edit"]))
        + '</div>'
        '<div id="fl-rd" class="tg b" style="left:350px; top:930px; font-size:72px; opacity:0">Ready &#10003;</div>'
        # line 7: short and long on one screen, each with its platforms
        '<div id="fl-fm" style="position:absolute; inset:0; opacity:0">'
        '<div style="position:absolute; left:120px; top:150px; font-family:Inter; font-weight:800; font-size:48px; color:var(--accent-2)">Shorts</div>'
        '<div id="fl-sf" style="position:absolute; left:120px; top:220px; width:270px; height:480px; border-radius:22px; overflow:hidden; border:5px solid var(--accent-2); box-sizing:border-box; opacity:0">'
        + cam_media("a", s, e + FADE, "width:100%; height:100%; object-fit:cover; object-position:50% 35%") + '</div>'
        + "".join(f'<div id="fl-g{k}" style="position:absolute; left:{430 + 140 * k}px; top:405px; width:110px; height:110px; border-radius:50%; background:#FFFFFF; opacity:0"><img src="assets/logos/{n}.svg" style="position:absolute; left:25px; top:25px; width:60px; height:60px" /></div>' for k, n in enumerate(["tiktok", "youtube", "instagram"]))
        + '<div style="position:absolute; left:120px; top:740px; font-family:Inter; font-weight:800; font-size:48px; color:var(--accent)">Long videos</div>'
        + f'<div id="fl-lf" style="position:absolute; left:120px; top:810px; width:600px; height:338px; border-radius:18px; overflow:hidden; border:5px solid var(--accent); box-sizing:border-box; opacity:0">{video("fl-lv", "assets/broll/draft-v1.mp4", e - s + FADE)}</div>'
        + "".join(f'<div id="fl-h{k}" style="position:absolute; left:{760 + 140 * k}px; top:924px; width:110px; height:110px; border-radius:50%; background:#FFFFFF; opacity:0"><img src="assets/logos/{n}.svg" style="position:absolute; left:25px; top:25px; width:60px; height:60px" /></div>' for k, n in enumerate(["youtube", "x"]))
        + '</div>')
js = qjs + [f'    tl.fromTo("#fl-t{k}, #fl-r{k}", {{ opacity: 0, y: 24 }}, {{ opacity: 1, y: 0, duration: 0.3, ease: "power2.out" }}, {round(0.6 + 0.15 * k, 3)});' for k in range(3)]
js += [f'    tl.fromTo("#fl-cur", {{ opacity: 0, x: 0, y: 0 }}, {{ opacity: 1, x: -430, y: -820, duration: 0.6, ease: "power2.inOut" }}, {round(tn - 0.6, 3)});',
       SHOW("#fl-hl", tn, 0.15), f'    tl.to("#fl-t0", {{ scale: 0.96, duration: 0.08, yoyo: true, repeat: 1 }}, {tn});']
# paste: the rest goes, the chosen video moves up, Claude's box rises
js += [f'    tl.to("#fl-t1, #fl-r1, #fl-t2, #fl-r2, #fl-r0, #fl-hl, #fl-cur", {{ opacity: 0, duration: 0.25 }}, {round(tp - 0.1, 3)});',
       f'    tl.to("#fl-t0", {{ x: 280, y: 150, scale: 1.1, duration: 0.5, ease: "power3.inOut" }}, {round(tp - 0.1, 3)});',
       RISE("#fl-b", tp + 0.15)] + pjs
# line 6: crossfade into one checklist; each step ticks on its word, then Ready
t6, t7 = at(CUT(L0(6)), s), at(CUT(L0(7)), s)
ticks = [at(T(6, w), s) for w in ["skill", "through", "step", "minutes"]]
trd = at(T(6, "ready"), s)
js += [f'    tl.to("#fl-a, #fl-b", {{ opacity: 0, duration: 0.4, ease: "power1.inOut" }}, {round(t6, 3)});',
       f'    tl.fromTo("#fl-ck", {{ opacity: 0, y: 30 }}, {{ opacity: 1, y: 0, duration: 0.45, ease: "power2.out" }}, {round(t6 + 0.1, 3)});']
for k, t in enumerate(ticks):
    js += [POP_IN(f"#fl-c{k}", t), f'    tl.to("#fl-n{k}", {{ color: "#F4EFEA", duration: 0.2 }}, {round(t, 3)});']
js += [POP_IN("#fl-rd", trd)]
# line 7: crossfade to short and long side by side, logos with each
js += [f'    tl.to("#fl-ck, #fl-rd", {{ opacity: 0, duration: 0.35, ease: "power1.inOut" }}, {round(t7, 3)});',
       f'    tl.to("#fl-fm", {{ opacity: 1, duration: 0.35, ease: "power1.inOut" }}, {round(t7 + 0.1, 3)});',
       RISE("#fl-sf", tsh - 0.1)] + [POP_IN(f"#fl-g{k}", tsh + 0.1 + 0.12 * k) for k in range(3)]
js += [RISE("#fl-lf", tlo - 0.1)] + [POP_IN(f"#fl-h{k}", tlo + 0.1 + 0.12 * k) for k in range(2)]
scene("flow", html, js, TYPE_CSS, why="pick, paste, build, format")
pop(T(5, "niche"), "click on the video"); pop(T(5, "paste"), "paste into Claude")
for w in ["skill", "through", "step", "minutes"]:
    pop(T(6, w), w, v=0.18)
pop(T(6, "ready"), "Ready", "pop-a.mp3", 0.3); pop(T(7, "Shorts"), "Shorts"); pop(T(7, "long"), "Long videos")

# ================= 9. Open source, then the link (one card at a time) =================
s9, e9 = S["l9"], S["l9c"]   # the link card leaves when the front camera returns on "Copy"
html = ('    <div id="os-t" class="tg a" style="left:330px; top:190px; font-size:52px">Open source</div>'
        '<div id="os-l" style="position:absolute; left:90px; right:150px; top:120px; padding:22px 30px; border-radius:28px; background:rgba(20,20,22,0.9); border:2px solid rgba(255,255,255,0.14); opacity:0; z-index:5; font-family:Inter; color:var(--ink)">'
        '<div style="display:flex; align-items:center; gap:18px"><img src="assets/logos/github.svg" style="width:54px; height:54px" />'
        '<div><div style="font-size:30px; opacity:0.7">github.com/zentesimal</div><div style="font-size:42px; font-weight:700">ai-avatar-video-automation</div></div></div>'
        '<div style="margin-top:14px; font-size:34px; font-weight:700; color:var(--accent-2)">Link in the comments &#8595;</div></div>')
to, tl_ = at(T(9, "open"), s9), at(T(9, "The"), s9)
js = [POP_IN("#os-t", to), f'    tl.to("#os-t", {{ opacity: 0, duration: 0.2 }}, {round(tl_ - 0.25, 3)});', POP_IN("#os-l", tl_)]
overlay("oss", s9, e9, html, js, why="open source")
pop(T(9, "open"), "Open source", "pop-a.mp3", 0.3); pop(T(9, "The"), "link")

# ---------- captions, every line (Shorts autoplay muted) ----------
for n, a, b, hl in [(0, "Hey", "one", "video"), (1, "I", "minutes", "minutes"), (2, "Look", "new", "new"), (3, "They", "works", "copy"),
                    (4, "so", "scratch", "scratch"), (5, "Find", "Claude", "Claude"), (6, "and", "ready", "ready"), (7, "Shorts", "both", "both"),
                    (8, "This", "way", "This"), (9, "It's", "ChatGPT", "open"), (10, "and", "create", "create")]:
    base = V.CAP_CSS
    if n <= 1:   # hook: two faces stacked, so the captions sit on the dividing line instead of over the bottom mouth
        V.CAP_CSS = base.replace("bottom: 600px;", "bottom: 985px;")
    V.captions(f"cap{n}", n, a, b, hl, per=3)
    V.CAP_CSS = base

V.build(title="Short 1", music="assets/bgm/music.wav",
        intro="Short 1 (9:16), draft 16: one idea per screen. Real avatar in the hook (on top the Daylight studio clasic look from the front, below the dark studio from the front) and in lines 8 to 10 (dark studio, front camera except “The link’s in the comments” in 3/4; line 8 with no punch-in); outside those stretches the cameras are a still frame. Every B-roll fades in and out over 0.3 s.",
        music_note="Music: the lo-fi track from video 4, about 25 dB under the voice.", end_fade_key="none")

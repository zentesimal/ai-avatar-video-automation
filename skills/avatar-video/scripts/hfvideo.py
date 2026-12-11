"""hfvideo: build a HyperFrames edit of an avatar video (two cameras + brand graphics + sound map)
from the word timestamps of the approved voice.

A video's gen.py does:

    import sys; sys.path.insert(0, "<skill>/scripts"); import hfvideo as V
    from hfvideo import T, E, L0, CUT, IN, OUT
    V.setup(HERE, voice_ts=".../voice-timestamps.json", script_md=".../script.md", dur=211.4)
    V.shots([...]); V.punch([...])          # cut list
    S, shot_end = V.S, V.shot_end
    V.card(...); V.pill(...); ...           # graphics map, in time order
    V.build(title="...", intro="...")       # writes index.html, compositions/, CUTS.md

Every time comes from the voice: T(line, word, k) is the start of the k-th `word` in script line
`line`, E(...) its end, L0(line) the line start, CUT(t) = t - 0.1 (cut just before a sentence).
Script lines are the rows "| n | ... | text | ..." of the script markdown (text in column 3).

Env vars read by build():
  VIDEO_UNTIL  avatar videos (assets/cams/cam-a.mp4, cam-b.mp4) cover 0..VIDEO_UNTIL; later shots use
               the stills cam-a.jpg / cam-b.jpg with a "placeholder" tag. Default: the whole video.
  RENDER_UNTIL root duration (quick partial renders). Prefer `render --start X --end Y` instead.
"""
import json, os, re

# ---------- state (reset by setup) ----------
HERE = DUR = None
LINE, NUMS, TEXTS = {}, [], []
SHOTS, PUNCH, KEYS, S = [], [], [], {}
COMPS, HOSTS, SFX = {}, [], []
DUR_OF = {"pop-a.mp3": 0.37, "pop-b.mp3": 0.06, "whoosh.wav": 1.5, "key.wav": 0.035, "chime.wav": 1.4}

norm = lambda s: re.sub(r"[^a-z0-9']", "", s.lower().replace("’", "'"))


W, H = 1920, 1080

# ---------- brand ----------
# The styles below are written with the default brand's values. A brand file (JSON) swaps them on output:
#   {"colors": {"ground": "#..", "ground-2": "#..", "ink": "#..", "ink-muted": "#..", "accent": "#..",
#               "accent-2": "#..", "highlight-text": "#.."},
#    "fonts": {"display": "Fraunces", "body": "Inter"}}      # each font as assets/fonts/<name>.woff2
# Looked up in order: setup(brand=...), $AVATAR_VIDEO_BRAND, <mockup>/brand.json, <profile>/brand.json
# (<profile> = $AVATAR_VIDEO_PROFILE, else ~/.avatar-video/profile, else the older <skill>/profile).
# Missing keys keep the default.
DEFAULT_BRAND = {"colors": {"ground": "#141416", "ground-2": "#1C1C20", "ink": "#F4EFEA", "ink-muted": "#B9B2AC",
                            "accent": "#E2725B", "accent-2": "#F2B84B", "highlight-text": "#2B110B"},
                 "fonts": {"display": "Fraunces", "body": "Inter"}}
SWAP = []

# On-screen words the graphics write, per video language. setup(lang=...) picks one; a "labels" object in
# the brand file overrides single words (any language: copy "en" and translate it).
LABELS = {
    "en": {"step": "Step", "subscribe": "Subscribe", "subscribed": "Subscribed", "ai_answer": "AI answer",
           "ai_agent": "AI agent", "source": "Source"},
    "es": {"step": "Paso", "subscribe": "Suscribirse", "subscribed": "Suscrito", "ai_answer": "Respuesta de la IA",
           "ai_agent": "Agente de IA", "source": "Fuente"},
}
L = dict(LABELS["en"])

def _rgb(h):
    h = h.lstrip("#"); return ",".join(str(int(h[i:i + 2], 16)) for i in (0, 2, 4))

def profile_dir():
    """The private profile folder: $AVATAR_VIDEO_PROFILE, else ~/.avatar-video/profile, else <skill>/profile (older installs)."""
    skill = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    for d in (os.environ.get("AVATAR_VIDEO_PROFILE"), "~/.avatar-video/profile", f"{skill}/profile"):
        if d and os.path.isdir(os.path.expanduser(d)):
            return os.path.expanduser(d)
    return os.path.expanduser(os.environ.get("AVATAR_VIDEO_PROFILE") or "~/.avatar-video/profile")

def load_brand(path=None):
    """Set the brand used by every scene and index.html written after this call."""
    for cand in (path, os.environ.get("AVATAR_VIDEO_BRAND"), HERE and f"{HERE}/brand.json", f"{profile_dir()}/brand.json"):
        if cand and os.path.exists(os.path.expanduser(cand)):
            path = cand; break
    else:
        path = None
    SWAP.clear()
    if not path:
        return
    b = json.load(open(os.path.expanduser(path)))
    L.update(b.get("labels", {}))
    for k, old in DEFAULT_BRAND["colors"].items():
        new = b.get("colors", {}).get(k)
        if new and new.upper() != old.upper():
            SWAP.append((old, new))
            SWAP.append((_rgb(old), _rgb(new)))   # the same color written as rgba(r,g,b,a), e.g. card surfaces
    for k, old in DEFAULT_BRAND["fonts"].items():
        new = b.get("fonts", {}).get(k)
        if new and new != old:
            SWAP.append((f'"{old}"', f'"{new}"')); SWAP.append((f"fonts/{old}.woff2", f"fonts/{new}.woff2"))

def branded(s):
    for old, new in SWAP:
        s = s.replace(old, new)
    return s


def setup(here, voice_ts, script_md, dur, size=(1920, 1080), brand=None, lang=None):
    """Load word times and split them into script lines. size=(1080, 1920) for a vertical video.
    brand: path to a brand JSON (see load_brand); default AVATAR_VIDEO_BRAND or the built-in brand.
    lang: language of the on-screen words (LABELS); default $AVATAR_VIDEO_LANG, else "en"."""
    global HERE, DUR, NUMS, TEXTS, W, H
    HERE, DUR = here, dur
    lang = lang or os.environ.get("AVATAR_VIDEO_LANG") or "en"
    L.clear(); L.update(LABELS["en"]); L.update(LABELS.get(lang, {}))
    load_brand(brand)   # after HERE, so a per-video mockup/brand.json is found (it can override L)
    W, H = size
    LINE.clear(); SHOTS.clear(); PUNCH.clear(); KEYS.clear(); S.clear(); COMPS.clear(); HOSTS.clear(); SFX.clear()
    words = [x for x in json.load(open(voice_ts)) if x["text"] != "pause"]
    rows = [l for l in open(script_md) if re.match(r"^\| \d+ \|", l)]
    TEXTS = [re.sub(r"\[.*?\]", "", r.split("|")[3]).strip() for r in rows]
    NUMS = [int(r.split("|")[1]) for r in rows]
    wn = [norm(x["text"]) for x in words]
    i = 0
    for n, tx in zip(NUMS, TEXTS):
        st = i
        for t in [norm(t) for t in re.split(r"[\s\-]+", tx) if norm(t)]:
            j = i
            while j < len(wn) and wn[j] != t and j < i + 3:
                j += 1
            i = j + 1 if j < len(wn) and wn[j] == t else i + 1
        LINE[n] = [(wn[k], words[k]["start_time"], words[k]["end_time"]) for k in range(st, i)]


def T(line, word, k=1):
    """Start time of the k-th occurrence of `word` in script line `line`."""
    hits = [s for (w, s, e) in LINE[line] if w == norm(word)]
    if len(hits) < k:
        raise KeyError(f"{word!r} #{k} not in line {line}: {[w for w, _, _ in LINE[line]]}")
    return round(hits[k - 1], 3)

def E(line, word, k=1):
    hits = [e for (w, s, e) in LINE[line] if w == norm(word)]
    return round(hits[k - 1], 3)

L0 = lambda n: LINE[n][0][1]          # line start
CUT = lambda t: round(t - 0.1, 3)     # cut 0.1 s before the next sentence


def shots(lst):
    """lst: [(key, start, kind, camera, why)]; kind: cam | pip | chapter | full."""
    SHOTS[:] = lst; KEYS[:] = [k for k, *_ in lst]
    S.clear(); S.update({k: s for k, s, *_ in lst})

def punch(lst):
    """[(in, out)] digital zoom to 120 % on the camera layer."""
    PUNCH[:] = lst

def shot_end(key):
    i = KEYS.index(key)
    return S[KEYS[i + 1]] if i + 1 < len(KEYS) else DUR


# ---------- shared styles (default brand; see load_brand) ----------
FONTS = """
    @font-face { font-family: "Fraunces"; src: url("assets/fonts/Fraunces.woff2") format("woff2"); font-weight: 100 900; }
    @font-face { font-family: "Inter"; src: url("assets/fonts/Inter.woff2") format("woff2"); font-weight: 100 900; }
    #root { position: absolute; inset: 0; background: transparent; --ground: #141416; --ground-2: #1C1C20; --ink: #F4EFEA; --ink-muted: #B9B2AC; --accent: #E2725B; --accent-2: #F2B84B; --hl-text: #2B110B; }
    .surface { background: rgba(28,28,32,0.92); }
    .label { font-family: "Inter"; font-weight: 600; text-transform: uppercase; letter-spacing: 0.1em; color: var(--accent-2); font-size: 32px; }
    .card { position: absolute; left: 110px; top: 250px; width: 460px; padding: 32px 38px 36px; border: 3px solid var(--accent); border-radius: 20px; opacity: 0; }
    .card .title { margin-top: 12px; font-family: "Fraunces"; font-weight: 600; font-size: 54px; line-height: 1.08; color: var(--ink); }
    .card .sub { margin-top: 16px; font-family: "Inter"; font-weight: 400; font-size: 34px; line-height: 1.25; color: var(--ink-muted); }
    .pill { position: absolute; left: 110px; top: 90px; display: flex; align-items: center; gap: 20px; padding: 14px 34px; border: 2px solid rgba(255,255,255,0.12); border-radius: 100px; opacity: 0; white-space: nowrap; }
    .pill.has-num { padding-left: 14px; }
    .pill .num { width: 64px; height: 64px; border-radius: 50%; background: var(--accent-2); color: var(--hl-text); font-family: "Inter"; font-weight: 700; font-size: 30px; display: flex; align-items: center; justify-content: center; }
    .pill .txt { font-family: "Inter"; font-weight: 600; font-size: 38px; color: var(--ink); }
    .row { display: flex; align-items: center; gap: 18px; margin-top: 22px; opacity: 0; }
    .row .dot { flex: none; width: 52px; height: 52px; border-radius: 50%; background: var(--accent-2); color: var(--hl-text); font-family: "Inter"; font-weight: 700; font-size: 28px; display: flex; align-items: center; justify-content: center; }
    .row .t { font-family: "Inter"; font-weight: 600; font-size: 36px; line-height: 1.15; color: var(--ink); }
"""
SCR_BG = "position: absolute; inset: 0; background: radial-gradient(circle at 85% 15%, rgba(226,114,91,0.18), rgba(226,114,91,0) 50%), var(--ground);"


def scene(cid, css, html, js):
    return f"""<template>
  <style>{FONTS}{css}
  </style>
  <div id="root" data-composition-id="{cid}" data-width="{W}" data-height="{H}">
{html}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
{js}
    window.__timelines["{cid}"] = tl;
  </script>
</template>
"""

def add(cid, start, end, html, js, css="", track=3, kind="graphics", pop=True, why=""):
    """Register one graphic (a sub-composition shown from start to end, global seconds)."""
    start = round(start, 3); dur = round(end - start, 3)
    COMPS[f"compositions/{cid}.html"] = scene(cid, css, html, js)
    HOSTS.append((cid, start, dur, track, kind))
    if pop:
        SFX.append((round(start - 0.04, 3), "pop-a.mp3" if len(SFX) % 2 == 0 else "pop-b.mp3", 0.3, why or cid))
    return start

def sfx(t, f, vol, why):
    SFX.append((round(t, 3), f, vol, why))

IN = lambda sel, t=0, frm="x: -36": f'    tl.fromTo("{sel}", {{ opacity: 0, {frm} }}, {{ opacity: 1, {frm.split(":")[0]}: 0, duration: 0.35, ease: "power3.out" }}, {round(t,3)});'
OUT = lambda sel, t: f'    tl.to("{sel}", {{ opacity: 0, duration: 0.3, ease: "power2.in" }}, {round(t,3)});'


# ---------- overlays on the presenter ----------
def card(cid, start, end, label, title, sub=None, top=250):
    """Side card: amber label, Fraunces title, muted sub. On the free side of the frame."""
    html = f"""    <div id="{cid}-c" class="card surface" data-hold="true" style="top:{top}px">
      <div class="label">{label}</div>
      <div class="title">{title}</div>{f'<div class="sub">{sub}</div>' if sub else ''}
    </div>"""
    add(cid, start, end, html, IN(f"#{cid}-c") + "\n" + OUT(f"#{cid}-c", end - start - 0.32), why=f"card {title}")

def pill(cid, start, end, text, num=None, top=90):
    """One-line key idea, top left (or `top`), optional amber number."""
    n = f'<div class="num">{num}</div>' if num else ""
    html = f'    <div id="{cid}-p" class="pill surface{" has-num" if num else ""}" style="top:{top}px">{n}<div class="txt">{text}</div></div>'
    add(cid, start, end, html, IN(f"#{cid}-p", 0, "y: -18") + "\n" + OUT(f"#{cid}-p", end - start - 0.32), why=f"pill {text}")

def listcard(cid, start, end, label, items, check=False, top=250):
    """items: [(text, global_time)] each row lands on its word with its own pop."""
    rows = "\n".join(
        f'      <div id="{cid}-r{k}" class="row"><div class="dot">{"&#10003;" if check else f"{k+1:02d}"}</div><div class="t">{t}</div></div>'
        for k, (t, _) in enumerate(items))
    html = f'    <div id="{cid}-c" class="card surface" data-hold="true" style="top:{top}px">\n      <div class="label">{label}</div>\n{rows}\n    </div>'
    js = [IN(f"#{cid}-c")]
    for k, (t, gt) in enumerate(items):
        js.append(IN(f"#{cid}-r{k}", gt - start, "x: -20"))
        if gt - start > 0.15:
            SFX.append((round(gt - 0.04, 3), "pop-b.mp3", 0.25, f"{'check' if check else 'item'}: {t}"))
    js.append(OUT(f"#{cid}-c", end - start - 0.32))
    add(cid, start, end, html, "\n".join(js), why=f"list {label}")

def pill_row(cid, start, end, segs):
    """Several pills in a row at the top, each on its word: segs [(text, global_time)]."""
    css = """
    .w3 { position: absolute; left: 110px; top: 90px; display: flex; gap: 14px; }
    .w3 .seg { padding: 14px 30px; border: 2px solid rgba(255,255,255,0.12); border-radius: 100px; font-family: "Inter"; font-weight: 600; font-size: 38px; color: var(--ink); opacity: 0; }
"""
    add(cid, start, end, '    <div class="w3">' + "".join(f'<div id="{cid}-{k}" class="seg surface">{t}</div>' for k, (t, _) in enumerate(segs)) + "</div>",
        "\n".join([IN(f"#{cid}-{k}", gt - start, "y: -18") for k, (_, gt) in enumerate(segs)] + [OUT(".w3 .seg", end - start - 0.32)]), css, why=segs[0][0])

def name_card(start, name, dur=2.6):
    """Name lower third, the first time the presenter appears. Name only."""
    css = """
    .lower { position: absolute; left: 120px; bottom: 120px; padding: 22px 36px 26px; border: 3px solid var(--accent); border-radius: 20px; opacity: 0; }
    .lower .name { margin-top: 6px; font-family: "Fraunces"; font-weight: 700; font-size: 60px; line-height: 1; color: var(--ink); }
"""
    add("name", start, start + dur, f"""    <div id="name-l" class="lower surface">
      <div class="name" data-var-text="name_name">{name}</div>
    </div>""", IN("#name-l") + "\n" + OUT("#name-l", dur - 0.32), css, why="name card")

CAP_CSS = """
    .grp { position: absolute; left: 120px; bottom: 110px; text-shadow: 0 2px 4px rgba(0,0,0,0.55), 0 0 24px rgba(0,0,0,0.45); font-family: "Inter"; font-weight: 600; font-size: 76px; line-height: 1.1; color: #FFFFFF; white-space: nowrap; opacity: 0; visibility: hidden; }
    .w { display: inline-block; opacity: 0; margin-right: 0.22em; }
    .w:last-child { margin-right: 0; }
    .hl { text-shadow: none; background: var(--accent); color: var(--hl-text); border-radius: 10px; padding: 0 14px; }
"""
def captions(cid, line, first, last, hl, per=3):
    """Big word-by-word captions for words first..last of a line, in groups of `per`; `hl` boxed."""
    ws = LINE[line]
    a = next(k for k, x in enumerate(ws) if x[0] == norm(first))
    last, nth = (last.split("#") + ["1"])[:2]   # "shot#2": the 2nd "shot" after `first`
    b = [k for k, x in enumerate(ws) if k >= a and x[0] == norm(last.split("-")[-1])][int(nth) - 1]
    raw = re.split(r"\s+", re.sub(r"\[.*?\]", "", TEXTS[NUMS.index(line)]))
    raw = [r for r in raw if norm(r)]
    toks, k = [], 0
    for r in raw:   # one caption word per written word; a hyphenated word spans several voice tokens
        n = len([x for x in re.split(r"-", r) if norm(x)])
        toks.append((r.strip(",:."), ws[k][1], ws[k + n - 1][2], k, k + n - 1)); k += n
    sel = [(t, st, en) for (t, st, en, k0, k1) in toks if k0 >= a and k1 <= b]
    groups = [sel[k:k + per] for k in range(0, len(sel), per)]
    start = sel[0][1] - 0.05; end = sel[-1][2] + 0.6
    html, js = [], []
    for g, grp in enumerate(groups):
        spans = "".join(f'<span id="{cid}-g{g}w{k}" class="w{" hl" if norm(t) == norm(hl) else ""}">{t}</span>' for k, (t, _, _) in enumerate(grp))
        html.append(f'    <div id="{cid}-g{g}" class="grp">{spans}</div>')
        gs = grp[0][1] - start - 0.02
        ge = (groups[g + 1][0][1] - start - 0.02) if g + 1 < len(groups) else end - start
        js.append(f'    tl.set("#{cid}-g{g}", {{ opacity: 1, visibility: "visible" }}, {round(gs,3)});')
        for k, (t, s, _) in enumerate(grp):
            lt = round(s - start, 3)
            if norm(t) == norm(hl):
                js.append(f'    tl.fromTo("#{cid}-g{g}w{k}", {{ opacity: 0, scale: 0.8 }}, {{ opacity: 1, scale: 1, duration: 0.18, ease: "back.out(1.6)" }}, {lt});')
                SFX.append((round(s - 0.02, 3), "pop-b.mp3", 0.3, f"tone: highlighted word '{t}'"))
            else:
                js.append(f'    tl.fromTo("#{cid}-g{g}w{k}", {{ opacity: 0, y: 10 }}, {{ opacity: 1, y: 0, duration: 0.1, ease: "power2.out" }}, {lt});')
        js.append(f'    tl.to("#{cid}-g{g}", {{ opacity: 0, duration: 0.12, ease: "power2.in" }}, {round(ge-0.12,3)});')
        js.append(f'    tl.set("#{cid}-g{g}", {{ opacity: 0, visibility: "hidden" }}, {round(ge,3)});')
    add(cid, start, end, "\n".join(html), "\n".join(js), CAP_CSS, track=5, kind="captions", pop=False)


# ---------- typing ----------
TYPE_CSS = """
    .typed { white-space: pre-wrap; }
    .typed .ch { display: none; }
    .caret { display: inline-block; width: 3px; height: 1em; margin-left: 2px; vertical-align: -0.12em; background: currentColor; }
"""
def typing(cid, text, t0, t1, glob, clicks=True):
    """Typed text: one hidden span per character shown in order between t0 and t1 (scene time).
    Returns (html, js). A soft key click every other character, from `glob` (scene start).
    Put the html inside an element with class "typed" and add TYPE_CSS to the scene css."""
    html = "".join(f'<span id="{cid}-k{k}" class="ch">{c}</span>' for k, c in enumerate(text)) + f'<span id="{cid}-caret" class="caret"></span>'
    step = (t1 - t0) / max(len(text), 1)
    js = [f'    tl.set("#{cid}-k{k}", {{ display: "inline" }}, {round(t0 + step * k, 3)});' for k in range(len(text))]
    if clicks:
        SFX.extend((round(glob + t0 + step * k, 3), "key.wav", 0.18, f"key click: {cid}") for k in range(0, len(text), 2))
    return html, js

def blink(sel, t0, t1):
    """Caret blink between t0 and t1 (finite repeat: HyperFrames forbids infinite)."""
    n = max(int((t1 - t0) / 0.5) - 1, 0)
    return f'    tl.to("{sel}", {{ opacity: 0, duration: 0.25, ease: "steps(1)", repeat: {n}, yoyo: true }}, {round(t0, 3)});' if n else ""


def ai_answer(cid, start, end, question, typed_end, source_at, source="competitor.com", ask_label="Ask AI"):
    """Side card: the question types itself in a chat box, the answer bars come in, then the cited
    source pops on `source_at` (global). typed_end is scene time (usually E(line, last word) - start)."""
    css = TYPE_CSS + f"""
    .aiq {{ position: absolute; left: 110px; top: 230px; width: 470px; padding: 30px 34px 34px; border: 3px solid var(--accent); border-radius: 20px; opacity: 0; }}
    .aiq .inp {{ margin-top: 14px; min-height: 120px; padding: 18px 22px; border-radius: 14px; background: rgba(244,239,234,0.08); font-family: "Inter"; font-weight: 600; font-size: 32px; line-height: 1.3; color: var(--ink); }}
    .aiq .ans {{ margin-top: 24px; opacity: 0; }}
    .aiq .bar {{ height: 16px; border-radius: 8px; background: rgba(244,239,234,0.18); margin-top: 18px; opacity: 0; }}
    .aiq .src {{ display: inline-block; margin-top: 26px; padding: 10px 20px; border-radius: 12px; border: 2px solid var(--accent-2); font-family: "Inter"; font-weight: 600; font-size: 30px; color: var(--accent-2); opacity: 0; }}
"""
    s, e = start, end
    typed, tjs = typing(cid, question, 0.35, typed_end, s)
    add(cid, s, e, f"""    <div id="{cid}-c" class="aiq surface" data-hold="true">
      <div class="label">{ask_label}</div>
      <div class="inp typed">{typed}</div>
      <div id="{cid}-ans" class="ans"><div class="label">{L["ai_answer"]}</div>
        <div id="{cid}-b0" class="bar" style="width:92%"></div><div id="{cid}-b1" class="bar" style="width:80%"></div><div id="{cid}-b2" class="bar" style="width:66%"></div>
        <div id="{cid}-src" class="src">Source: {source}</div>
      </div>
    </div>""", "\n".join([IN(f"#{cid}-c")] + tjs + [
        f'    tl.to("#{cid}-caret", {{ opacity: 0, duration: 0.1 }}, {round(typed_end + 0.15, 3)});',
        f'    tl.to("#{cid}-ans", {{ opacity: 1, duration: 0.25 }}, {round(typed_end + 0.2, 3)});'] +
        [IN(f"#{cid}-b{k}", typed_end + 0.3 + 0.15 * k, "x: -16") for k in range(3)] + [
        f'    tl.fromTo("#{cid}-src", {{ opacity: 0, scale: 0.85 }}, {{ opacity: 1, scale: 1, duration: 0.3, ease: "back.out(1.6)" }}, {round(source_at - s, 3)});',
        OUT(f"#{cid}-c", e - s - 0.32)]), css, why="question to the AI")
    SFX.append((round(source_at - 0.02, 3), "pop-b.mp3", 0.3, "tone: the cited site appears"))

def prompt_box(cid, start, end, text, label="Prompt for Claude", p="pr"):
    """Prompt box over the desk (bottom centre) that types the exact instruction."""
    css = TYPE_CSS + """
    .pr { position: absolute; left: 50%; bottom: 90px; width: 1320px; margin-left: -660px; padding: 26px 32px; border: 3px solid var(--accent); border-radius: 20px; opacity: 0; }
    .pr .txt { margin-top: 10px; font-family: "Inter"; font-weight: 500; font-size: 36px; color: var(--ink); white-space: nowrap; }
"""
    h, j = typing(p, text, 0.3, min(2.2, end - start - 1.0), start)
    add(cid, start, end, f"""    <div id="{p}-c" class="pr surface">
      <div class="label">{label}</div>
      <div id="{p}-t" class="txt typed">{h}</div>
    </div>""", "\n".join([IN(f"#{p}-c", 0, "y: 20")] + j + [OUT(f"#{p}-c", end - start - 0.32)]), css, why="prompt box")

def subscribe(cid, start, end):
    """Subscribe button that gets clicked and turns into Subscribed."""
    css = """
    .sub-b { position: absolute; left: 120px; bottom: 140px; padding: 22px 44px; border-radius: 100px; background: var(--accent); color: var(--hl-text); font-family: "Inter"; font-weight: 700; font-size: 44px; opacity: 0; }
    .sub-done { position: absolute; left: 120px; bottom: 140px; padding: 22px 44px; border-radius: 100px; background: #3A3A40; color: var(--ink); font-family: "Inter"; font-weight: 700; font-size: 44px; opacity: 0; }
"""
    s, e = start, end
    add(cid, s, e, f"""    <div id="sub-b" class="sub-b">{L["subscribe"]}</div>
    <div id="sub-d" class="sub-done">{L["subscribed"]} &#10003;</div>""", "\n".join([
        f'    tl.fromTo("#sub-b", {{ opacity: 0, scale: 0.7 }}, {{ opacity: 1, scale: 1, duration: 0.35, ease: "back.out(1.7)" }}, 0);',
        f'    tl.to("#sub-b", {{ scale: 0.92, duration: 0.08 }}, 0.9);', f'    tl.set("#sub-b", {{ opacity: 0 }}, 0.98);',
        f'    tl.fromTo("#sub-d", {{ opacity: 0, scale: 0.92 }}, {{ opacity: 1, scale: 1, duration: 0.15 }}, 0.98);',
        OUT("#sub-d", e - s - 0.32)]), css, why="Subscribe button")
    SFX.append((round(s + 0.94, 3), "pop-b.mp3", 0.35, "click on Subscribe"))


# ---------- full-screen chapter card ----------
CH_CSS = """
    .ch { position: absolute; inset: 0; background: radial-gradient(circle at 85% 15%, rgba(226,114,91,0.22), rgba(226,114,91,0) 55%), var(--ground); opacity: 0; }
    .ch .step { position: absolute; left: 200px; top: 360px; padding: 10px 26px; border: 2px solid var(--accent-2); border-radius: 100px; }
    .ch .big { position: absolute; left: 200px; top: 450px; font-family: "Fraunces"; font-weight: 700; font-size: 140px; line-height: 1; color: var(--ink); }
    .ch .line { position: absolute; left: 204px; top: 640px; width: 0; height: 6px; background: var(--accent); }
    .ch .sum { position: absolute; left: 200px; top: 680px; font-family: "Inter"; font-weight: 400; font-size: 40px; color: var(--ink-muted); }
"""
def chapter(cid, start, end, n, title, summary):
    """'Step 0N' chapter card, full screen, with a short chime (not a whoosh) as the title lands."""
    html = f"""    <div id="{cid}-bg" class="ch">
      <div id="{cid}-step" class="step label">{L["step"]} 0{n}</div>
      <div id="{cid}-big" class="big">{title}</div>
      <div id="{cid}-line" class="line"></div>
      <div id="{cid}-sum" class="sum">{summary}</div>
    </div>"""
    d = end - start
    js = f"""    tl.fromTo("#{cid}-bg", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.25, ease: "power1.out" }}, 0);
    tl.fromTo("#{cid}-step", {{ opacity: 0, y: 16 }}, {{ opacity: 1, y: 0, duration: 0.35, ease: "power3.out" }}, 0.1);
    tl.fromTo("#{cid}-big", {{ opacity: 0, y: 24 }}, {{ opacity: 1, y: 0, duration: 0.45, ease: "power3.out" }}, 0.18);
    tl.fromTo("#{cid}-line", {{ width: 0 }}, {{ width: 180, duration: 0.4, ease: "power2.out" }}, 0.45);
    tl.fromTo("#{cid}-sum", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.3, ease: "power1.out" }}, 0.6);
    tl.set("#{cid}-bg", {{ opacity: 1 }}, {round(d - 0.04, 3)});"""
    add(cid, start, end, html, js, CH_CSS, track=4, pop=False)
    SFX.append((round(start + 0.1, 3), "chime.wav", 0.35, f"chime: STEP 0{n} card"))


# ---------- B-roll screens (shot kind "pip" with the presenter in a window, or "full") ----------
WIN_CSS = f"""
    .scr {{ {SCR_BG} }}
    .tip {{ position: absolute; left: 140px; top: 46px; padding: 14px 34px; border: 2px solid rgba(255,255,255,0.12); border-radius: 100px; font-family: "Inter"; font-weight: 600; font-size: 38px; color: var(--ink); opacity: 0; white-space: nowrap; }}
    .bar {{ position: absolute; left: 0; top: 0; right: 0; height: 74px; background: #2A2A2F; display: flex; align-items: center; padding: 0 22px; gap: 12px; z-index: 2; }}
    .dot {{ width: 16px; height: 16px; border-radius: 50%; background: #55555C; }}
    .url {{ margin-left: 18px; flex: 1; height: 44px; border-radius: 22px; background: #1C1C20; padding: 0 22px; display: flex; align-items: center; font-family: "Inter"; font-size: 24px; color: #D9D4CF; white-space: nowrap; overflow: hidden; }}
"""
WIN_IN = lambda sel: f'    tl.fromTo("{sel}", {{ opacity: 0, y: 30, scale: 0.97 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.4, ease: "power3.out" }}, 0);'
GLOGO = "".join(f'<span style="color:{c}">{l}</span>' for l, c in zip("Google", ["#4285F4", "#EA4335", "#FBBC05", "#4285F4", "#34A853", "#EA4335"]))

def browser_search(cid, start, end, query, enter_at, tip=None, tip_at=None, hits=None, p="br"):
    """An 'AI agent' browser: types google.com, the home page loads, the query types itself,
    Enter on `enter_at` (global) and the results come in. Leave ~1 s after enter_at for the results."""
    hits = hits or [("competitor.com › guides", "The 7 best tools for your market in 2027"), ("reviews-site.com › top", "Best tools for small teams, compared"),
                    ("another-vendor.io › blog", "How to choose a tool for your market"), ("forum.example › thread", "What do you all use for this?")]
    css = TYPE_CSS + WIN_CSS.replace(" z-index: 2;", "") + """
    .win { position: absolute; left: 140px; top: 150px; width: 1180px; height: 800px; border-radius: 18px; overflow: hidden; background: #FFFFFF; box-shadow: 0 30px 80px rgba(0,0,0,0.45); opacity: 0; }
    .agent { display: flex; align-items: center; gap: 10px; padding: 8px 18px; border-radius: 100px; background: rgba(242,184,75,0.16); color: var(--accent-2); font-family: "Inter"; font-weight: 700; font-size: 22px; letter-spacing: 0.08em; text-transform: uppercase; }
    .agent i { width: 12px; height: 12px; border-radius: 50%; background: var(--accent-2); }
    .home { position: absolute; left: 0; right: 0; top: 74px; bottom: 0; opacity: 0; }
    .logo { position: absolute; left: 0; right: 0; top: 190px; text-align: center; font-family: "Inter"; font-weight: 700; font-size: 120px; letter-spacing: -0.03em; }
    .box { position: absolute; left: 240px; width: 700px; top: 380px; height: 76px; border-radius: 38px; border: 2px solid #DADCE0; box-shadow: 0 2px 10px rgba(0,0,0,0.08); padding: 0 36px; display: flex; align-items: center; font-family: "Inter"; font-size: 30px; color: #202124; }
    .res { position: absolute; left: 0; right: 0; top: 74px; bottom: 0; opacity: 0; }
    .rtop { height: 104px; border-bottom: 1px solid #E8EAED; display: flex; align-items: center; gap: 30px; padding: 0 40px; }
    .rtop .lg { font-family: "Inter"; font-weight: 700; font-size: 44px; letter-spacing: -0.02em; }
    .rtop .sb { width: 640px; height: 56px; border-radius: 28px; border: 2px solid #DADCE0; padding: 0 26px; display: flex; align-items: center; font-family: "Inter"; font-size: 24px; color: #202124; }
    .hit { margin: 34px 0 0 190px; width: 760px; opacity: 0; }
    .hit .u { font-family: "Inter"; font-size: 20px; color: #4D5156; }
    .hit .t { margin-top: 6px; font-family: "Inter"; font-weight: 500; font-size: 30px; color: #1A0DAB; }
    .hit .d { margin-top: 10px; height: 14px; border-radius: 7px; background: #E8EAED; }
"""
    s = start
    u_html, u_js = typing(p + "u", "google.com", 0.45, 1.15, s)
    t_q0, t_go = 1.9, enter_at - s
    q_html, q_js = typing(p + "q", query, t_q0, t_go - 0.15, s)
    hits_html = "".join(f'<div id="{p}-h{k}" class="hit"><div class="u">{u}</div><div class="t">{t}</div><div class="d" style="width:{w}%"></div></div>'
                        for k, ((u, t), w) in enumerate(zip(hits, [96, 88, 92, 80])))
    qurl = "google.com/search?q=" + query.replace(" ", "+")
    html = f"""    <div class="scr"></div>
    <div id="{p}-tip" class="tip surface">{tip or ""}</div>
    <div id="{p}-win" class="win" data-hold="true">
      <div class="bar"><div class="dot"></div><div class="dot"></div><div class="dot"></div>
        <div class="url"><span id="{p}-u1" class="typed">{u_html}</span><span id="{p}-u2" style="display:none">{qurl}</span></div>
        <div class="agent"><i></i>{L["ai_agent"]}</div></div>
      <div id="{p}-home" class="home"><div class="logo">{GLOGO}</div><div class="box"><span class="typed">{q_html}</span></div></div>
      <div id="{p}-res" class="res"><div class="rtop"><div class="lg">{GLOGO}</div><div class="sb">{query}</div></div>{hits_html}</div>
    </div>"""
    js = [WIN_IN(f"#{p}-win")]
    js += u_js + [f'    tl.set("#{p}u-caret", {{ opacity: 0 }}, 1.35);',
                  f'    tl.to("#{p}-home", {{ opacity: 1, duration: 0.3, ease: "power1.out" }}, 1.4);']
    js += [blink(f"#{p}q-caret", 1.4, t_q0)] + q_js
    if tip:
        js.append(IN(f"#{p}-tip", tip_at - s, "y: -18"))
    js += [f'    tl.set("#{p}-u1", {{ display: "none" }}, {round(t_go, 3)});', f'    tl.set("#{p}-u2", {{ display: "inline" }}, {round(t_go, 3)});',
           f'    tl.to("#{p}-home", {{ opacity: 0, duration: 0.15 }}, {round(t_go, 3)});',
           f'    tl.to("#{p}-res", {{ opacity: 1, duration: 0.2 }}, {round(t_go + 0.1, 3)});']
    js += [IN(f"#{p}-h{k}", t_go + 0.25 + 0.12 * k, "y: 14") for k in range(len(hits))]
    add(cid, start, end, html, "\n".join(x for x in js if x), css, track=2, why="B-roll: the agent searches Google")
    if tip:
        SFX.append((round(tip_at - 0.04, 3), "pop-a.mp3", 0.3, f"pill: {tip}"))
    SFX.append((round(enter_at - 0.02, 3), "pop-b.mp3", 0.25, "Enter: the results appear"))

def site_scroll(cid, start, end, image, url, tip=None, scroll=2100, p="bl"):
    """A browser window scrolling down a tall real screenshot (scripts/site_capture.sh)."""
    css = WIN_CSS + """
    .win { position: absolute; left: 140px; top: 150px; width: 1180px; height: 800px; border-radius: 18px; overflow: hidden; background: #0B0B0D; box-shadow: 0 30px 80px rgba(0,0,0,0.45); opacity: 0; }
    .view { position: absolute; left: 0; right: 0; top: 74px; bottom: 0; overflow: hidden; }
    .page { position: absolute; left: 0; top: 0; width: 1180px; }
"""
    s, e = start, end
    add(cid, s, e, f"""    <div class="scr"></div>
    <div id="{p}-tip" class="tip surface">{tip or ""}</div>
    <div id="{p}-win" class="win" data-hold="true">
      <div class="bar"><div class="dot"></div><div class="dot"></div><div class="dot"></div><div class="url">{url}</div></div>
      <div class="view"><img id="{p}-page" class="page" src="{image}" alt="" /></div>
    </div>""", "\n".join(x for x in [
        WIN_IN(f"#{p}-win"),
        IN(f"#{p}-tip", 0.2, "y: -18") if tip else "",
        f'    tl.fromTo("#{p}-page", {{ y: 0 }}, {{ y: -{scroll}, duration: {round(e - s - 0.9, 3)}, ease: "power1.inOut" }}, 0.5);'] if x),
        css, track=2, why=f"B-roll: {url}")

def post_cite(cid, start, end, image, url, question_at, visits_at, switch_at, cited_at, ask,
              chip="A customer question", visits="Visits from search", hl=(385, 342, 625, 94), p="b7"):
    """Full-screen B-roll in two beats: a real post (image = top crop of the page) with its title boxed
    as a customer question and a 'visits' line rising; then an AI answer that cites that post.
    hl = (left, top, width, height) of the title box in frame pixels."""
    css = WIN_CSS.replace(" z-index: 2;", "") + f"""
    .win {{ position: absolute; left: 120px; top: 150px; width: 1180px; height: 721px; border-radius: 18px; overflow: hidden; background: #0B0B0D; box-shadow: 0 30px 80px rgba(0,0,0,0.45); opacity: 0; }}
    .shot {{ position: absolute; left: 0; top: 74px; width: 1180px; }}
    .hlbox {{ position: absolute; left: {hl[0]}px; top: {hl[1]}px; width: {hl[2]}px; height: {hl[3]}px; border: 4px solid var(--accent-2); border-radius: 12px; opacity: 0; }}
    .side {{ position: absolute; left: 1350px; width: 460px; }}
    .chipq {{ top: 345px; padding: 14px 26px; border-radius: 100px; background: var(--accent-2); color: var(--hl-text); font-family: "Inter"; font-weight: 700; font-size: 30px; width: auto; opacity: 0; }}
    .visits {{ top: 470px; padding: 26px 30px 30px; border: 3px solid var(--accent); border-radius: 20px; opacity: 0; }}
    .visits svg {{ display: block; margin-top: 16px; }}
    .ai7 {{ position: absolute; left: 410px; top: 170px; width: 1100px; padding: 40px 48px 46px; border: 3px solid var(--accent); border-radius: 26px; opacity: 0; }}
    .ai7 .ask {{ margin-left: auto; width: fit-content; padding: 18px 28px; border-radius: 22px 22px 6px 22px; background: rgba(244,239,234,0.12); font-family: "Inter"; font-weight: 600; font-size: 38px; color: var(--ink); }}
    .ai7 .bar7 {{ height: 20px; border-radius: 10px; background: rgba(244,239,234,0.18); margin-top: 24px; opacity: 0; }}
    .ai7 .src {{ display: flex; align-items: center; gap: 22px; margin-top: 36px; padding: 16px 22px; border-radius: 16px; border: 3px solid var(--accent-2); background: rgba(242,184,75,0.12); opacity: 0; }}
    .ai7 .src img {{ width: 190px; height: 104px; object-fit: cover; object-position: 50% 45%; border-radius: 10px; }}
    .ai7 .src .k {{ font-family: "Inter"; font-weight: 600; font-size: 24px; color: var(--accent-2); text-transform: uppercase; letter-spacing: 0.1em; }}
    .ai7 .src .u {{ margin-top: 6px; font-family: "Inter"; font-weight: 600; font-size: 34px; color: var(--ink); }}
"""
    s = start
    r = lambda t: round(t - s, 3)
    html = f"""    <div class="scr"></div>
    <div id="{p}-win" class="win" data-hold="true">
      <div class="bar"><div class="dot"></div><div class="dot"></div><div class="dot"></div><div class="url">{url}</div></div>
      <img class="shot" src="{image}" alt="" />
    </div>
    <div id="{p}-hl" class="hlbox"></div>
    <div id="{p}-q" class="side chipq">{chip}</div>
    <div id="{p}-v" class="side visits surface"><div class="label">{visits}</div>
      <svg width="400" height="170" viewBox="0 0 400 170"><path d="M0 165 H400" stroke="rgba(244,239,234,0.15)" stroke-width="2"/>
        <path id="{p}-line" d="M4 160 C 70 155, 110 140, 160 118 S 250 70, 300 52 S 370 20, 396 10" fill="none" stroke="#E2725B" stroke-width="7" stroke-linecap="round" stroke-dasharray="520" stroke-dashoffset="520"/></svg></div>
    <div id="{p}-ai" class="ai7 surface" data-hold="true">
      <div class="label">{L["ai_answer"]}</div>
      <div class="ask">"{ask}"</div>
      <div id="{p}-a0" class="bar7" style="width:94%"></div><div id="{p}-a1" class="bar7" style="width:86%"></div><div id="{p}-a2" class="bar7" style="width:70%"></div>
      <div id="{p}-src" class="src"><img src="{image}" alt="" /><div><div class="k">{L["source"]}</div><div class="u">{url}</div></div></div>
    </div>"""
    js = [f'    tl.fromTo("#{p}-win", {{ opacity: 0, y: 30, scale: 0.97 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.45, ease: "power3.out" }}, 0);',
          f'    tl.fromTo("#{p}-hl", {{ opacity: 0, scale: 1.06 }}, {{ opacity: 1, scale: 1, duration: 0.3, ease: "power3.out" }}, {r(question_at - 0.2)});',
          IN(f"#{p}-q", r(question_at - 0.1), "x: -24"),
          IN(f"#{p}-v", r(visits_at), "x: -24"),
          f'    tl.to("#{p}-line", {{ strokeDashoffset: 0, duration: 1.1, ease: "power2.inOut" }}, {r(visits_at + 0.2)});',
          f'    tl.to(["#{p}-win", "#{p}-hl", "#{p}-q", "#{p}-v"], {{ opacity: 0, x: -60, duration: 0.3, ease: "power2.in" }}, {r(switch_at)});',
          f'    tl.fromTo("#{p}-ai", {{ opacity: 0, y: 40 }}, {{ opacity: 1, y: 0, duration: 0.4, ease: "power3.out" }}, {r(switch_at + 0.2)});']
    js += [IN(f"#{p}-a{k}", r(switch_at + 0.6 + 0.15 * k), "x: -16") for k in range(3)]
    js.append(f'    tl.fromTo("#{p}-src", {{ opacity: 0, scale: 0.9 }}, {{ opacity: 1, scale: 1, duration: 0.35, ease: "back.out(1.6)" }}, {r(cited_at - 0.05)});')
    add(cid, start, end, html, "\n".join(js), css, track=2, why="B-roll: real post")
    SFX.extend([(round(question_at - 0.14, 3), "pop-b.mp3", 0.3, "customer question"),
                (round(visits_at - 0.04, 3), "pop-a.mp3", 0.25, "visitas"),
                (round(cited_at - 0.08, 3), "chime.wav", 0.25, "te cita la IA")])

def phone_notification(cid, start, end, notif_at, items, app="Blog Desk", icon="B", title="Daily run: done",
                       clock="8:02", date="Thursday, December 3"):
    """A drawn iPhone-style lock screen; the notification drops in on `notif_at` with a chime and
    each item (html, global_time) lights up amber as it is said."""
    css = f"""
    .scr {{ {SCR_BG} }}
    .phone {{ position: absolute; left: 700px; top: 40px; width: 500px; height: 1000px; border-radius: 78px; background: #1B1B1F; padding: 14px; box-shadow: 0 0 0 3px #3A3A42, 0 40px 90px rgba(0,0,0,0.55); opacity: 0; }}
    .btn {{ position: absolute; width: 6px; border-radius: 3px; background: #3A3A42; }}
    .lock {{ position: relative; width: 100%; height: 100%; border-radius: 64px; overflow: hidden; background: radial-gradient(circle at 30% 20%, #E2725B 0%, rgba(226,114,91,0) 45%), radial-gradient(circle at 80% 75%, #F2B84B 0%, rgba(242,184,75,0) 40%), linear-gradient(160deg, #3B1F1A, #141416 70%); }}
    .island {{ position: absolute; left: 50%; top: 18px; width: 130px; height: 38px; margin-left: -65px; border-radius: 19px; background: #000; }}
    .sbar {{ position: absolute; left: 44px; right: 40px; top: 22px; display: flex; justify-content: space-between; font-family: "Inter"; font-weight: 600; font-size: 22px; color: #FFF; }}
    .date {{ position: absolute; left: 0; right: 0; top: 112px; text-align: center; font-family: "Inter"; font-weight: 600; font-size: 26px; color: rgba(255,255,255,0.85); }}
    .clock {{ position: absolute; left: 0; right: 0; top: 140px; text-align: center; font-family: "Inter"; font-weight: 700; font-size: 132px; letter-spacing: -0.03em; color: rgba(255,255,255,0.95); }}
    .notif {{ position: absolute; left: 18px; right: 18px; top: 360px; padding: 20px 22px 24px; border-radius: 34px; background: rgba(245,240,236,0.82); backdrop-filter: none; opacity: 0; }}
    .nh {{ display: flex; align-items: center; gap: 12px; font-family: "Inter"; font-size: 20px; color: rgba(20,20,22,0.55); }}
    .nh .ic {{ width: 40px; height: 40px; border-radius: 10px; background: #E2725B; color: #fff; font-family: "Fraunces"; font-weight: 700; font-size: 26px; display: flex; align-items: center; justify-content: center; }}
    .nh .an {{ flex: 1; font-weight: 600; text-transform: uppercase; letter-spacing: 0.04em; }}
    .ttl {{ margin-top: 12px; font-family: "Inter"; font-weight: 700; font-size: 27px; color: #141416; }}
    .it {{ margin-top: 8px; font-family: "Inter"; font-size: 25px; line-height: 1.3; color: #2A2A30; border-radius: 8px; padding: 2px 6px; margin-left: -6px; }}
    .it b {{ font-weight: 700; }}
    .home {{ position: absolute; left: 50%; bottom: 14px; width: 150px; height: 6px; margin-left: -75px; border-radius: 3px; background: rgba(255,255,255,0.8); }}
"""
    s = start
    html = ['    <div class="scr"></div>', '    <div id="ph" class="phone" data-hold="true">'
            '<div class="btn" style="left:-8px;top:200px;height:60px"></div><div class="btn" style="left:-8px;top:290px;height:100px"></div><div class="btn" style="right:-8px;top:250px;height:140px"></div>'
            f'<div class="lock"><div class="island"></div><div class="sbar"><span>{clock}</span><span>5G &#9646;</span></div>'
            f'<div class="date">{date}</div><div class="clock">{clock}</div>'
            f'<div id="nt" class="notif"><div class="nh"><div class="ic">{icon}</div><div class="an">{app}</div><div>now</div></div>'
            f'<div class="ttl">{title}</div>'
            + "".join(f'<div id="it{k}" class="it">{t}</div>' for k, (t, _) in enumerate(items)) + '</div><div class="home"></div></div></div>']
    js = [f'    tl.fromTo("#ph", {{ opacity: 0, y: 60 }}, {{ opacity: 1, y: 0, duration: 0.5, ease: "power3.out" }}, 0);',
          f'    tl.fromTo("#nt", {{ opacity: 0, y: -60, scale: 0.96 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.45, ease: "back.out(1.4)" }}, {round(notif_at - s, 3)});']
    for k, (_, gt) in enumerate(items):
        js.append(f'    tl.fromTo("#it{k}", {{ backgroundColor: "rgba(242,184,75,0)" }}, {{ backgroundColor: "rgba(242,184,75,0.55)", duration: 0.2 }}, {round(gt - s, 3)});')
        js.append(f'    tl.to("#it{k}", {{ backgroundColor: "rgba(242,184,75,0)", duration: 0.5 }}, {round(gt - s + 1.1, 3)});')
    add(cid, start, end, "\n".join(html), "\n".join(js), css, track=2, why="notification")
    SFX.append((round(notif_at - 0.04, 3), "chime.wav", 0.3, "phone notification"))
    SFX.extend((round(gt - 0.04, 3), "pop-b.mp3", 0.25, f"punto: {re.sub('<.*?>', '', t)}") for t, gt in items)


# ---------- output ----------
def build(title="Mockup", intro="", music="assets/bgm/music.wav", music_note="", end_fade_key="end"):
    """Write index.html, compositions/*.html and CUTS.md (cut list, graphics map, sound map)."""
    # the voice is assets/voice.wav; folders made before the rename keep assets/voz.wav
    music_tag = (f'      <!-- Music bed: looped, about 25 dB under the voice, out over the last second -->\n'
                 f'      <audio id="music" class="clip" src="{music}" data-start="0" data-duration="{DUR}" data-track-index="8" data-volume="0.08" data-fade-in="0.5" data-fade-out="1.2"></audio>'
                 if music and os.path.exists(f"{HERE}/{music}") else "      <!-- No music: add one at assets/bgm/music.wav (or pass music=...) and run gen.py again -->")
    if "No music" in music_tag:
        print(f"no music at {music}: the edit has none until you add it")
    VOICE_SRC = "assets/voz.wav" if not os.path.exists(f"{HERE}/assets/voice.wav") and os.path.exists(f"{HERE}/assets/voz.wav") else "assets/voice.wav"
    until = float(os.environ.get("VIDEO_UNTIL", DUR + 1))
    cams, tags = [], []
    for k, (key, st, kind, cam, why) in enumerate(SHOTS, 1):
        en = shot_end(key); d = round(en - st, 3)
        if kind in ("chapter", "full"):
            continue
        src = f"assets/cams/cam-{cam.lower()}.jpg"
        vid = en <= until + 0.05
        if kind == "cam":
            if vid:
                cams.append(f'      <video id="s{k:02d}" class="clip cam" src="assets/cams/cam-{cam.lower()}.mp4" muted playsinline data-start="{st}" data-duration="{d}" data-media-start="{st}" data-track-index="0"></video>')
            else:
                cams.append(f'      <img id="s{k:02d}" class="clip cam" src="{src}" data-start="{st}" data-duration="{d}" data-track-index="0" alt="" />')
                tags.append(f'      <div id="t{k:02d}" class="clip tag" data-start="{st}" data-duration="{d}" data-track-index="7">CAM {cam} · placeholder</div>')
        else:
            if key == end_fade_key:
                d = round(d - 0.65, 3)
            if vid:
                cams.append(f'      <video id="s{k:02d}" class="clip pip" src="assets/cams/cam-{cam.lower()}.mp4" muted playsinline data-start="{st}" data-duration="{d}" data-media-start="{st}" data-track-index="6"></video>')
            else:
                cams.append(f'      <img id="s{k:02d}" class="clip pip" src="{src}" data-start="{st}" data-duration="{d}" data-track-index="6" alt="" />')
    hosts = "\n".join(
        f'      <div id="{h}" data-composition-id="{h}" data-composition-src="compositions/{h}.html" data-start="{s}" data-duration="{d}" data-track-index="{tr}" data-track-kind="{kd}" data-width="{W}" data-height="{H}"></div>'
        for h, s, d, tr, kd in HOSTS)
    SFX.sort()
    fx = "\n".join(f'      <audio id="fx{k:02d}" class="clip" src="assets/sfx/{f}" data-start="{max(s,0)}" data-duration="{DUR_OF[f]}" data-track-index="9" data-volume="{v}"></audio>' for k, (s, f, v, _) in enumerate(SFX, 1))
    pz = [f'      tl.set("#cams", {{ scale: 1.2 }}, {round(a,3)});\n      tl.set("#cams", {{ scale: 1 }}, {round(b,3)});' for a, b in PUNCH]
    index = f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      @font-face {{ font-family: "Inter"; src: url("assets/fonts/Inter.woff2") format("woff2"); font-weight: 100 900; }}
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: {W}px; height: {H}px; overflow: hidden; background: #141416; }}
      #cams {{ position: absolute; inset: 0; transform-origin: 50% 30%; }}
      .cam {{ position: absolute; left: 0; top: 0; width: {W}px; height: {H}px; object-fit: cover; }}
      .pip {{ position: absolute; right: 60px; bottom: 60px; width: 480px; height: 270px; object-fit: cover; border: 4px solid #E2725B; border-radius: 12px; z-index: 20; }}
      .tag {{ position: absolute; right: 40px; top: 36px; padding: 8px 16px; border-radius: 8px; background: rgba(0,0,0,0.55); color: #F2B84B; font-family: "Inter"; font-weight: 600; font-size: 24px; letter-spacing: 0.06em; z-index: 30; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{os.environ.get('RENDER_UNTIL', DUR)}" data-width="{W}" data-height="{H}">
      <!-- Cameras: placeholders (one still per camera) until the avatar is generated. Cut list in CUTS.md -->
      <div id="cams">
{chr(10).join(c for c in cams if 'class="clip cam"' in c)}
      </div>
{chr(10).join(c for c in cams if 'class="clip pip"' in c)}
{chr(10).join(tags)}

      <!-- Voice: the approved take, leveled to -16 LUFS -->
      <audio id="voice" class="clip" src="{VOICE_SRC}" data-start="0" data-duration="{DUR}" data-track-index="1" data-volume="1"></audio>
{music_tag}

      <!-- Sound map (CUTS.md) -->
{fx}

      <!-- Graphics -->
{hosts}
    </div>
    <script>
      const tl = gsap.timeline({{ paused: true }});
      tl.set("#cams", {{ scale: 1, transformOrigin: "50% 30%" }}, 0);
{chr(10).join(pz)}
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""
    os.makedirs(f"{HERE}/compositions", exist_ok=True)
    open(f"{HERE}/index.html", "w").write(branded(index))
    for p, c in COMPS.items():
        open(f"{HERE}/{p}", "w").write(branded(c))

    fmt = lambda t: f"{int(t//60)}:{t%60:05.2f}"
    md = [f"# {title}: cuts, graphics and sound", "", intro, "",
          "## Cut list", "", "| # | In | Length | Shot | Why |", "|---|---|---|---|---|"]
    for k, (key, st, kind, cam, why) in enumerate(SHOTS, 1):
        lab = {"cam": f"Cam {cam}", "pip": f"Graphic + window {cam}", "chapter": "Chapter card", "full": "Full-screen B-roll"}[kind]
        md.append(f"| {k} | {fmt(st)} | {shot_end(key)-st:.1f} s | {lab} | {why} |")
    md += ["", f"Punch-ins al 120 % sobre A: " + ", ".join(f"{fmt(a)} a {fmt(b)}" for a, b in PUNCH) + ".",
           f"Average: a cut every {DUR/len(SHOTS):.1f} s (aim for 5 to 7 s, counting punch-ins and graphics as a change).", "",
           "## Graphics map", "", "| In | Out | Graphic |", "|---|---|---|"]
    for h, s, d, tr, kd in sorted(HOSTS, key=lambda x: x[1]):
        md.append(f"| {fmt(s)} | {fmt(s+d)} | {h} ({kd}) |")
    md += ["", "## Sound map", "", "| At | Effect | Volume | What triggers it |", "|---|---|---|---|"]
    for s, f, v, why in SFX:
        md.append(f"| {fmt(max(s,0))} | {f} | {v} | {why} |")
    md += ["", music_note]
    open(f"{HERE}/CUTS.md", "w").write("\n".join(md) + "\n")
    print(f"{len(SHOTS)} shots, {len(HOSTS)} graphics, {len(SFX)} sound effects")

"""Video 3 "Self-Healing Autopilot SEO Blog" (3:31, English): the real edit, written with hfvideo.
Copy it next to a new video as mockup/gen.py and replace SHOTS, PUNCH and the graphics map.
Run from the mockup folder: python3 gen.py
"""
import os, sys
sys.path.insert(0, os.path.expanduser(os.environ.get("AVATAR_VIDEO_SKILL", "~/.claude/skills/avatar-video") + "/scripts"))  
import hfvideo as V
from hfvideo import T, E, L0, CUT, IN, OUT, SCR_BG

HERE = os.path.dirname(os.path.abspath(__file__))
VID = os.path.dirname(HERE)   # the video folder: script, voice, timestamps
V.setup(HERE, voice_ts=f"{VID}/voz-heygen-palmer-v3-timestamps.json", script_md=f"{VID}/guion-v3.md", dur=211.4)

# ---------- cut list: (key, start, kind, camera, why); kind: cam | pip | chapter | full ----------
V.shots([
    ("l0", 0, "cam", "A", "Hook from the thumbnail, wide shot"),
    ("pages", CUT(T(0, "is")), "pip", "B", "Page 1 and Page 2 as in the thumbnail, presenter in a window"),
    ("l1", CUT(L0(1)), "cam", "A", "The test: ask ChatGPT; punch-in on 'Whose website'"),
    ("l2", CUT(L0(2)), "cam", "B", "Short payoff of the hook"),
    ("l3", CUT(L0(3)), "cam", "A", "Introduction with a name card; punch-in on 'Every single day'"),
    ("l4", CUT(L0(4)), "cam", "B", "Why: AI searches the web"),
    ("browser", CUT(T(4, "When")), "pip", "B", "B-roll: the agent opens Google and types the search"),
    ("search", CUT(L0(5)), "pip", "A", "How AI searches: several searches, search engines, top results"),
    ("l6", CUT(T(6, "So")), "cam", "B", "Payoff: big captions 'never even reads it'"),
    ("l7", CUT(L0(7)), "full", None, "B-roll: the blog brings visitors and AI quotes you"),
    ("l8", CUT(L0(8)), "cam", "B", "Short line, contrast"),
    ("l9", CUT(L0(9)), "cam", "A", "Being consistent; punch-in on 'consistent'"),
    ("l10", CUT(L0(10)), "cam", "B", "Promise: 3 steps and the phone at the end"),
    ("ch1", CUT(L0(11)), "chapter", None, "STEP 01 in full screen"),
    ("l12", CUT(L0(12)), "cam", "B", "Source 01"),
    ("l13", CUT(L0(13)), "cam", "A", "Source 02"),
    ("l14", CUT(L0(14)), "cam", "B", "Source 03"),
    ("l15", CUT(L0(15)), "cam", "A", "No duplicates"),
    ("demand", CUT(T(15, "And")), "pip", "B", "Demand on Google and AI assistants, presenter in a window"),
    ("ch2", CUT(L0(16)), "chapter", None, "STEP 02 in full screen"),
    ("l16", CUT(T(16, "Every")), "cam", "A", "Every figure checked"),
    ("l17", CUT(L0(17)), "cam", "B", "The three scores"),
    ("l18", CUT(L0(18)), "cam", "A", "Score bar and Draft; punch-in on 'It doesn't go live'"),
    ("ch3", CUT(L0(19)), "chapter", None, "STEP 03 in full screen"),
    ("l19", CUT(T(19, "Then")), "cam", "B", "Publishing list with checks"),
    ("l20", CUT(L0(20)), "cam", "A", "Self-healing with big captions"),
    ("l21", CUT(L0(21)), "cam", "B", "Back in the queue, same URL"),
    ("phone", CUT(L0(22)), "pip", "A", "Proof: the summary on the phone"),
    ("l23", CUT(L0(23)), "cam", "B", "Autopilot or checkpoints"),
    ("l24", CUT(L0(24)), "cam", "A", "Recap with the 3 steps"),
    ("l25", CUT(L0(25)), "cam", "B", "Honesty: big captions"),
    ("blog", CUT(L0(26)), "pip", "A", "B-roll: scroll through zentesimal.com/blog"),
    ("l26", CUT(T(26, "It's")), "cam", "A", "Open source"),
    ("l27", CUT(L0(27)), "cam", "B", "Prompt box for Claude"),
    ("l28", CUT(L0(28)), "cam", "A", "Subscribe"),
    ("end", CUT(L0(29)), "pip", "B", "Closing: Page 2 from the thumbnail comes back"),
])
V.punch([  # (in, out) on camera A, 120 %
    (CUT(T(1, "Whose")), CUT(L0(2))),
    (CUT(T(3, "Every")), CUT(T(3, "Or"))),
    (CUT(T(9, "consistent")), CUT(T(9, "So"))),
    (CUT(T(18, "doesn't", 2)) - 0.12, CUT(T(18, "sits"))),
])
S, shot_end, add, SFX = V.S, V.shot_end, V.add, V.SFX

# ---------- custom graphic for this video: Page 1 / Page 2 like the thumbnail ----------
PAGES_CSS = f"""
    .scr {{ {SCR_BG} }}
    .pg {{ position: absolute; top: 150px; width: 560px; height: 560px; border-radius: 24px; padding: 34px 36px; opacity: 0; }}
    .pg1 {{ left: 140px; background: #F4EFEA; }}
    .pg2 {{ left: 760px; background: #232328; border: 2px solid rgba(255,255,255,0.08); }}
    .tab {{ display: inline-block; padding: 8px 22px; border-radius: 12px; font-family: "Inter"; font-weight: 700; font-size: 34px; }}
    .pg1 .tab {{ background: #2F6BFF; color: #FFFFFF; }}
    .pg2 .tab {{ background: #3A3A40; color: #B9B2AC; }}
    .ln {{ height: 18px; border-radius: 9px; margin-top: 28px; }}
    .pg1 .ln {{ background: rgba(20,20,22,0.16); }} .pg1 .ln.hi {{ background: #2F6BFF; opacity: 0.75; }}
    .pg2 .ln {{ background: rgba(244,239,234,0.10); }}
    .web {{ position: absolute; right: 0; top: 0; width: 220px; height: 220px; }}
    .rip {{ position: absolute; right: 70px; bottom: 50px; width: 120px; height: 150px; border-radius: 60px 60px 8px 8px; background: #4A4A52; color: #B9B2AC; font-family: "Fraunces"; font-weight: 700; font-size: 38px; display: flex; align-items: center; justify-content: center; opacity: 0; }}
    .ai {{ position: absolute; top: 70px; width: 104px; height: 104px; border-radius: 50%; background: var(--accent-2); color: var(--hl-text); font-family: "Inter"; font-weight: 800; font-size: 36px; display: flex; align-items: center; justify-content: center; opacity: 0; }}
"""
WEB_SVG = '<svg class="web" viewBox="0 0 220 220"><g stroke="rgba(244,239,234,0.35)" stroke-width="2" fill="none"><path d="M220 0 L60 0 M220 0 L220 160 M220 0 L90 130 M220 0 L130 40 M220 0 L170 110"/><path d="M180 0 Q190 30 220 40"/><path d="M140 0 Q160 55 220 80"/><path d="M100 0 Q125 85 220 120"/><path d="M70 0 Q95 115 220 155"/></g></svg>'
def pages_html(cid, with_ai=True):
    lines1 = "".join(f'<div class="ln{" hi" if k in (0, 2) else ""}" style="width:{w}%"></div>' for k, w in enumerate([70, 92, 60, 88, 75, 82, 64]))
    lines2 = "".join(f'<div class="ln" style="width:{w}%"></div>' for w in [80, 66, 90, 58, 72])
    ai = "".join(f'<div id="{cid}-ai{k}" class="ai" style="left:{170 + k * 150}px">AI</div>' for k in range(3)) if with_ai else ""
    return f"""    <div class="scr"></div>
    <div id="{cid}-p1" class="pg pg1" data-hold="true"><div class="tab">Page 1</div>{lines1}</div>
    <div id="{cid}-p2" class="pg pg2" data-hold="true"><div class="tab">Page 2</div>{lines2}{WEB_SVG}<div id="{cid}-rip" class="rip">RIP</div></div>
{ai}"""

# ---------- graphics map, in time order ----------
# 0. Hook
s, e = S["pages"], S["l1"]
js = [IN("#pages-p1", 0.05, "y: 24"), IN("#pages-p2", 0.25, "y: 24"),
      f'    tl.fromTo("#pages-rip", {{ opacity: 0, y: 20 }}, {{ opacity: 1, y: 0, duration: 0.35, ease: "back.out(1.6)" }}, {round(T(0, "page") - s, 3)});']
js += [IN(f"#pages-ai{k}", T(0, "AI") - s + 0.15 * k, "y: -30") for k in range(3)]
js.append(f'    tl.to("#pages-p2", {{ opacity: 0.45, duration: 0.6, ease: "power1.inOut" }}, {round(T(0, "hardly") - s, 3)});')
add("pages", s, e, pages_html("pages"), "\n".join(js), PAGES_CSS, track=2, why="Page 1 and Page 2")
SFX.append((round(T(0, "page") - 0.04, 3), "pop-b.mp3", 0.3, "RIP gravestone on Page 2"))
SFX += [(round(T(0, "AI") - 0.04 + 0.15 * k, 3), "pop-b.mp3", 0.2, f"AI bubble {k + 1}") for k in range(3)]
# 1. Ask AI: typed question, answer quotes someone else's site
s = T(1, "Ask")
V.ai_answer("aiq", s, shot_end("l2") - 0.05, "What's the best tool for my market?", E(1, "market") - s, T(1, "shows"))
# 3. Name, then writes / reviews / fixes
V.name_card(T(3, "Palmer"), "Palmer")
V.pill_row("w3", T(3, "writes"), CUT(T(3, "Every")), [("Writes", T(3, "writes")), ("Reviews", T(3, "reviews")), ("Fixes", T(3, "fixes"))])
SFX += [(round(T(3, "reviews") - 0.04, 3), "pop-b.mp3", 0.3, "Reviews pill"), (round(T(3, "fixes") - 0.04, 3), "pop-a.mp3", 0.3, "Fixes pill")]
# 4. B-roll: the agent opens Google and searches
V.browser_search("browser", S["browser"], S["search"], "best tool for my market", T(4, "searches"),
                 tip="Not in its training? It searches the web", tip_at=T(4, "know"))
# 5-6. How AI search works (custom screen)
SRCH_CSS = f"""
    .scr {{ {SCR_BG} }}
    .q {{ position: absolute; left: 140px; top: 110px; padding: 22px 32px; border-radius: 22px; background: rgba(244,239,234,0.10); font-family: "Inter"; font-weight: 600; font-size: 40px; color: var(--ink); opacity: 0; }}
    .qs {{ position: absolute; left: 140px; top: 250px; display: flex; gap: 16px; }}
    .chip {{ padding: 12px 24px; border-radius: 100px; border: 2px solid rgba(244,239,234,0.25); font-family: "Inter"; font-weight: 500; font-size: 30px; color: var(--ink-muted); opacity: 0; white-space: nowrap; }}
    .en {{ position: absolute; left: 140px; top: 360px; display: flex; gap: 16px; }}
    .eng {{ padding: 12px 26px; border-radius: 14px; background: var(--accent-2); color: var(--hl-text); font-family: "Inter"; font-weight: 700; font-size: 32px; opacity: 0; }}
    .res {{ position: absolute; left: 140px; top: 480px; width: 1100px; }}
    .r {{ display: flex; align-items: center; gap: 22px; height: 64px; margin-bottom: 10px; padding: 0 24px; border-radius: 14px; background: rgba(244,239,234,0.07); font-family: "Inter"; font-size: 30px; color: var(--ink-muted); opacity: 0; }}
    .r .n {{ width: 40px; font-weight: 700; }}
    .r .bar {{ flex: 1; height: 16px; border-radius: 8px; background: rgba(244,239,234,0.16); }}
    .r .cite {{ padding: 6px 16px; border-radius: 10px; background: var(--accent); color: var(--hl-text); font-weight: 700; font-size: 26px; opacity: 0; }}
    .r.top {{ color: var(--ink); background: rgba(226,114,91,0.16); }}
    .r.p2 {{ opacity: 0; }}
"""
s, e = S["search"], S["l6"]
queries = ["best X for Y", "X vs Z", "is X worth it"]
engines = [("Google", T(5, "Google")), ("Bing", T(5, "Bing")), ("Brave", T(5, "Brave")), ("Own crawler", T(5, "crawler"))]
rows_html = "".join(
    f'<div id="sr-r{k}" class="r{" top" if k < 3 else " p2"}"><div class="n">{k + 1}</div><div class="bar"></div>'
    + (f'<div id="sr-c{k}" class="cite">Quoted</div>' if k < 3 else "") + "</div>" for k in range(5))
html = f"""    <div class="scr"></div>
    <div id="sr-q" class="q" data-hold="true">"What's the best tool for my market?"</div>
    <div class="qs">{"".join(f'<div id="sr-q{k}" class="chip">{t}</div>' for k, t in enumerate(queries))}</div>
    <div class="en">{"".join(f'<div id="sr-e{k}" class="eng">{t}</div>' for k, (t, _) in enumerate(engines))}</div>
    <div class="res" data-hold="true">{rows_html}</div>"""
tq = T(5, "few") - s
js = [IN("#sr-q", 0.05, "y: 20")]
js += [IN(f"#sr-q{k}", tq + 0.25 * k, "y: 14") for k in range(3)]
js += [IN(f"#sr-e{k}", gt - s, "y: 14") for k, (_, gt) in enumerate(engines)]
tr = T(6, "reads") - s
js += [IN(f"#sr-r{k}", tr + 0.12 * k, "x: -20") for k in range(3)]
js += [f'    tl.fromTo("#sr-r{k}", {{ opacity: 0 }}, {{ opacity: 0.35, duration: 0.3 }}, {round(tr + 0.36 + 0.12 * (k - 3), 3)});' for k in (3, 4)]
tc = T(6, "quotes") - s
js += [f'    tl.fromTo("#sr-c{k}", {{ opacity: 0, scale: 0.8 }}, {{ opacity: 1, scale: 1, duration: 0.25, ease: "back.out(1.6)" }}, {round(tc + 0.1 * k, 3)});' for k in range(3)]
add("search", s, e, html, "\n".join(js), SRCH_CSS, track=2, why="how AI searches")
SFX += [(round(T(5, "few") - 0.04 + 0.25 * k, 3), "pop-b.mp3", 0.2, f"search {k + 1}") for k in range(3)]
SFX += [(round(gt - 0.04, 3), "pop-a.mp3" if k % 2 else "pop-b.mp3", 0.25, f"search engine: {t}") for k, (t, gt) in enumerate(engines)]
SFX.append((round(T(6, "quotes") - 0.02, 3), "pop-b.mp3", 0.3, "tone: Quoted on the top results"))
V.captions("cap1", 6, "AI", "it", "never", per=3)
# 7. Full-screen B-roll: a real post brings visits, then an AI answer cites it
V.post_cite("broll7", S["l7"], shot_end("l7"), "assets/blog/post-nps.jpg", "zentesimal.com/blog/how-to-calculate-nps",
            question_at=T(7, "questions"), visits_at=T(7, "brings"), switch_at=T(7, "And") - 0.15, cited_at=T(7, "quoted"),
            ask="How do I calculate NPS?")
# 8-10. Problem and promise
V.pill("secs", T(8, "AI"), shot_end("l8") - 0.05, "AI writes in seconds")
V.pill("consistent", T(9, "consistent"), T(9, "So") - 0.4, "The hard part: being consistent")
V.pill("routine", T(9, "So"), shot_end("l9") - 0.05, "We automated the whole routine")
V.pill("steps", T(10, "three"), T(10, "And") - 0.35, "steps, every morning", num="3")
# STEP 01
V.chapter("ch1", S["ch1"], S["l12"], 1, "Find the gaps", "Three places, every morning")
V.card("src1", T(12, "Search"), shot_end("l12") - 0.05, "Source 01", "Search Console", "Searches you show up for, with no page that answers them")
V.card("src2", T(13, "Your"), shot_end("l13") - 0.05, "Source 02", "Competitors", "Words they rank for, and you don't")
V.card("src3", T(14, "third"), shot_end("l14") - 0.05, "Source 03", "Your team", "Any topic, from their phone")
V.pill("dupes", T(15, "makes"), shot_end("l15") - 0.05, "Already covered? It checks first")
DEM_CSS = f"""
    .scr {{ {SCR_BG} }}
    .dem {{ position: absolute; left: 140px; top: 150px; width: 1100px; }}
    .dem .h {{ font-family: "Fraunces"; font-weight: 700; font-size: 72px; color: var(--ink); margin-top: 14px; }}
    .kw {{ display: grid; grid-template-columns: 420px 1fr 1fr; gap: 24px; align-items: center; margin-top: 30px; font-family: "Inter"; font-size: 34px; color: var(--ink); opacity: 0; }}
    .kw.head {{ color: var(--ink-muted); font-size: 28px; text-transform: uppercase; letter-spacing: 0.1em; font-weight: 600; }}
    .kw .b {{ height: 26px; border-radius: 13px; background: var(--accent); }}
    .kw .b2 {{ height: 26px; border-radius: 13px; background: var(--accent-2); }}
    .note {{ position: absolute; left: 140px; bottom: 80px; font-family: "Inter"; font-size: 28px; color: var(--ink-muted); }}
"""
s, e = S["demand"], S["ch2"]
kws = [("blog automation", 70, 45), ("ai seo blog", 40, 85), ("auto blog writer", 55, 30)]
html = ['    <div class="scr"></div>', '    <div class="dem" data-hold="true">', '      <div class="label">Demand check</div>', '      <div class="h">The exact words people use</div>',
        '      <div id="kw-h" class="kw head"><div>Keyword</div><div>Google</div><div>AI assistants</div></div>']
html += [f'      <div id="kw-{k}" class="kw"><div>{t}</div><div><div class="b" style="width:{g}%"></div></div><div><div class="b2" style="width:{a}%"></div></div></div>' for k, (t, g, a) in enumerate(kws)]
html += ["    </div>", '    <div class="note">Mockup: example keywords, not real data</div>']
js = [IN("#kw-h", 0.2, "y: 14")] + [IN(f"#kw-{k}", 0.6 + 0.45 * k, "y: 14") for k in range(3)]
add("demand", s, e, "\n".join(html), "\n".join(js), DEM_CSS, track=2, why="demand screen")
# STEP 02
V.chapter("ch2", S["ch2"], S["l16"], 2, "Write, then grade", "Your own cases, your own numbers")
V.card("facts", T(16, "Every"), shot_end("l16") - 0.05, "Fact check", "Every figure, checked against its source", "No source? It's out")
V.listcard("scores", T(17, "scores"), shot_end("l17") - 0.05, "Three scores at once",
           [("Content quality", T(17, "good")), ("Ready for AI answers", T(17, "ready")), ("SEO fields", T(17, "SEO"))])
SB_CSS = """
    .sb .track { position: relative; margin-top: 26px; height: 34px; border-radius: 17px; background: rgba(244,239,234,0.14); }
    .sb .fill { position: absolute; left: 0; top: 0; height: 34px; width: 0; border-radius: 17px; background: var(--accent-2); }
    .sb .goal { position: absolute; left: 80%; top: -12px; width: 4px; height: 58px; background: var(--ink); }
    .sb .rnd { margin-top: 18px; font-family: "Inter"; font-weight: 600; font-size: 32px; color: var(--ink-muted); }
    .sb .draft { display: inline-block; margin-top: 26px; padding: 10px 22px; border-radius: 12px; background: var(--accent); color: var(--hl-text); font-family: "Inter"; font-weight: 700; font-size: 32px; letter-spacing: 0.08em; opacity: 0; }
"""
s, e = T(18, "rewrites"), shot_end("l18") - 0.05
r1, r2, r3 = T(18, "round") - s, T(18, "round", 2) - s, T(18, "And") - s
add("scorebar", s, e, """    <div id="sb-c" class="card surface sb" data-hold="true">
      <div class="label">Score, round by round</div>
      <div class="track"><div id="sb-f" class="fill"></div><div class="goal"></div></div>
      <div class="rnd">Goal: high score</div>
      <div id="sb-d" class="draft">DRAFT</div>
      <div id="sb-w" class="sub" style="opacity:0">Until someone takes a look</div>
    </div>""", "\n".join([IN("#sb-c"),
    f'    tl.to("#sb-f", {{ width: "38%", duration: 0.5, ease: "power2.out" }}, {round(r1, 3)});',
    f'    tl.to("#sb-f", {{ width: "58%", duration: 0.5, ease: "power2.out" }}, {round(r2, 3)});',
    f'    tl.to("#sb-f", {{ width: "71%", duration: 0.5, ease: "power2.out" }}, {round(r3, 3)});',
    f'    tl.fromTo("#sb-d", {{ opacity: 0, scale: 0.8 }}, {{ opacity: 1, scale: 1, duration: 0.25, ease: "back.out(1.6)" }}, {round(T(18, "draft") - s, 3)});',
    f'    tl.fromTo("#sb-w", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.3 }}, {round(T(18, "someone") - s, 3)});',
    OUT("#sb-c", e - s - 0.32)]), SB_CSS, why="score bar")
SFX.append((round(T(18, "draft") - 0.04, 3), "pop-b.mp3", 0.3, "DRAFT label"))
# STEP 03
V.chapter("ch3", S["ch3"], S["l19"], 3, "Publish and heal", "Then it keeps watching")
V.listcard("pub", T(19, "publishes"), shot_end("l19") - 0.05, "All in one go",
           [("Published at your time", T(19, "publishes")), ("Google and Bing asked to crawl", T(19, "crawl")), ("Linked from older posts", T(19, "links"))], check=True)
V.captions("cap2", 20, "my", "self-healing", "self-healing", per=3)
V.listcard("heal", T(21, "losing"), shot_end("l21") - 0.05, "Back in the queue",
           [("Losing positions", T(21, "losing")), ("A price changed", T(21, "changed")), ("Fixed. Same URL.", T(21, "fixed"))])
# 22. Proof: the phone
V.phone_notification("phone", S["phone"], S["l23"], T(22, "phone"),
                     [("Published: <b>1 post</b>", T(22, "published")), ("Waiting for you: <b>2 drafts</b>", T(22, "waiting")), ("Spent today: <b>$0.84</b>", T(22, "spent"))])
V.listcard("decide", T(23, "decide"), shot_end("l23") - 0.05, "You decide",
           [("Full autopilot", T(23, "autopilot")), ("Or it stops where you want", T(23, "stops"))])
V.pill("budget", T(23, "budget"), shot_end("l23") + 0.9, "Never over your budget", top=780)
V.listcard("recap", T(24, "finds"), shot_end("l24") - 0.05, "Quick recap",
           [("Finds the gaps", T(24, "finds")), ("Writes and grades itself", T(24, "writes")), ("Fixes what's out there", T(24, "fixes"))], check=True)
V.pill("promise", T(25, "promise"), shot_end("l25") - 0.05, "No ranking promises")
V.captions("cap3", 25, "Nobody", "can", "honest", per=3)
# 26-28. CTA
V.site_scroll("blog", S["blog"], S["l26"], "assets/blog/zentesimal-blog.jpg", "zentesimal.com/blog", tip="Built for our own blog")
V.pill("oss", T(26, "open"), shot_end("l26") - 0.05, "Open source · MIT · Free")
REPO = "github.com/zentesimal/automatic-seo-marketing-AI"
V.pill("desc", T(27, "description"), shot_end("l27") - 0.05, f"Repo: {REPO}")
V.prompt_box("prompt", T(27, "Just"), shot_end("l27") - 0.05, f"Install {REPO}")
V.subscribe("subscribe", T(28, "subscribe"), shot_end("l28") - 0.05)
# 29. Closing: back to Page 2, fade to black
END_CSS = PAGES_CSS + """
    .black { position: absolute; inset: 0; background: #000; opacity: 0; }
"""
s, e = S["end"], V.DUR
js = [IN("#end-p1", 0.05, "y: 24"), IN("#end-p2", 0.2, "y: 24"),
      f'    tl.fromTo("#end-rip", {{ opacity: 0, y: 20 }}, {{ opacity: 1, y: 0, duration: 0.35, ease: "back.out(1.6)" }}, {round(T(29, "dead") - s, 3)});',
      f'    tl.to("#end-p1", {{ opacity: 0.3, duration: 0.5 }}, {round(T(29, "second") - s, 3)});',
      f'    tl.fromTo("#end-black", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.6, ease: "power1.in" }}, {round(e - s - 0.65, 3)});']
add("end", s, e, pages_html("end", with_ai=False) + '\n    <div id="end-black" class="black"></div>', "\n".join(js), END_CSS, track=2, why="closing Page 2")
SFX.append((round(T(29, "dead") - 0.04, 3), "pop-a.mp3", 0.3, "RIP gravestone"))

V.build(title="Video 3 mockup", music="assets/bgm/lofi-long.wav",
        intro="Generated by `gen.py` from the word timings of the approved voice.",
        music_note="Music: 90 BPM lo-fi from the HeyGen library, looped, at 0.08 (about 25 dB under the voice), with a 1.2 s fade out. Voice at -16 LUFS. "
                   "Pops: woodblock by kwahmah_02 (CC BY, credit it in the description). Bell and key: synthesized (scripts/make_sfx.sh).")

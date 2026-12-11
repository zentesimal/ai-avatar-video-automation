#!/usr/bin/env python3
"""Cover (1080x1920) per short, for YouTube / Reels / TikTok: the hook card style with that short's own claim on top,
a frame of the short (the presenter) below. Writes youtube/<id>/cover/cover.png.   python3 make_covers.py"""
import os, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
COVERS = {  # id: (line 1, highlighted line, line 3, word in line 3 to mark, frame time)
    "short1-ai-never-reads-it": ("AI never reads", "page 2", "(of Google)", "Google", 1.0),
    "short2-not-the-writing": ("Writing isn't", "the hard part", "(consistency is)", "consistency", 1.0),
    "short3-self-healing-blog": ("A blog that", "fixes itself", "(same URL)", "same", 1.0),
}
for sid, (l1, l2, l3, mark, t) in COVERS.items():
    d = f"{HERE}/youtube/{sid}/cover"; os.makedirs(d, exist_ok=True)
    l3 = l3.replace(mark, f"<b>{mark}</b>")
    html = f"""<!DOCTYPE html><html><head><style>@font-face{{font-family:Th;src:local("Futura-CondensedExtraBold")}}
html,body{{margin:0;width:1080px;height:1076px;overflow:hidden;background:radial-gradient(circle at 50% 30%,#1d3354,#0b1220 70%);font-family:Th;color:#fff;text-transform:uppercase}}
.w{{position:absolute;inset:40px 0 0;display:flex;flex-direction:column;align-items:center;justify-content:center;transform:rotate(-2deg)}}
.l1{{font-size:128px;line-height:1;white-space:nowrap;text-shadow:0 8px 0 rgba(0,0,0,.5)}}
.l2{{font-size:150px;line-height:1;white-space:nowrap;color:#111;background:#FFD60A;padding:10px 34px 0;margin:18px 0;transform:skew(-6deg);box-shadow:0 10px 0 rgba(0,0,0,.45)}}
.l3{{font-size:84px;line-height:1.1;margin-top:18px;white-space:nowrap;text-shadow:0 6px 0 rgba(0,0,0,.5)}}
.l3 b{{color:#FFD60A;border-bottom:8px solid #FFD60A}}
</style></head><body><div class="w"><div class="l1">{l1}</div><div class="l2">{l2}</div><div class="l3">{l3}</div></div></body></html>"""
    hp, card = f"{d}/card.html", f"{d}/card.png"
    open(hp, "w").write(html)
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--window-size=1080,1076", f"--screenshot={card}", f"file://{hp}"], capture_output=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", f"{HERE}/{sid}.mp4", "-i", card, "-frames:v", "1",
                    "-filter_complex", "[0:v][1:v]overlay=0:0", f"{d}/cover.png"], check=True)
    os.remove(hp); os.remove(card)
    print(f"{d}/cover.png", os.path.getsize(f"{d}/cover.png") // 1024, "KB")

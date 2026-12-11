#!/usr/bin/env python3
"""Placeholder camera stills for the step 5 edit, for when there is no avatar video (or photo of the look) yet.

  placeholder_cams.py OUTDIR [--cams A,B] [--look light|dark]

Draws a flat illustration of a person at a desk in a small studio (shelf, plant, lamp, picture, laptop, mug) and
frames it per camera, so the user sees the kind of shot, the side angle and the punch-ins before any avatar exists:
  A  front, medium shot, centred           (the main camera)
  B  three-quarter side angle, tighter, person to the right, turned towards the left
  C  wide: the whole set
  D  close-up: face and shoulders
Writes OUTDIR/cam-<x>.jpg (1920x1080), which hfvideo uses while VIDEO_UNTIL=0. Rendered with headless Chrome
(needs the sandbox off). With a real still of the look (a frame of an earlier avatar video), use that instead.
"""
import argparse
import os
import subprocess
import sys
import tempfile

def _find_chrome():
    """$CHROME_PATH, else the usual macOS, Linux and Windows locations."""
    import shutil
    for c in (os.environ.get("CHROME_PATH"), "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
              shutil.which("google-chrome"), shutil.which("google-chrome-stable"), shutil.which("chromium"),
              shutil.which("chromium-browser"), r"C:\Program Files\Google\Chrome\Application\chrome.exe"):
        if c and os.path.exists(c):
            return c
    sys.exit("placeholder_cams: Chrome not found; install it or set CHROME_PATH")



LOOKS = {
    "light": dict(wall="#E9E2D6", wall2="#DCD3C4", side="#D2C8B8", wood="#B58B63", wood_top="#C9A27C", shelf="#9C7552",
                  hoodie="#3E4652", hoodie_dk="#323943", hair="#3B2A20", skin="#E2B896", skin_dk="#CC9F7E",
                  lamp="#F3D9A4", glow="#FFE7B0", glow_op=".22", accent="#7F77DD", text="#2B2B2B", frame="#4A4036", art="#9FB7C9",
                  laptop="#B9BDC4", leaf="#5E8C61", leaf2="#77A577", pot="#C7724C", mug="#F2F0EA"),
    "dark": dict(wall="#20242B", wall2="#2A2F38", side="#181B21", wood="#5A4636", wood_top="#6E5644", shelf="#4A3A2D",
                 hoodie="#55606F", hoodie_dk="#465060", hair="#1E1611", skin="#D9AE8C", skin_dk="#C29475",
                 lamp="#E8C887", glow="#F5D58E", glow_op=".10", accent="#7F77DD", text="#E8E8E8", frame="#111317", art="#4D6A80",
                 laptop="#8D929A", leaf="#4F7A52", leaf2="#62916A", pot="#9E5A3C", mug="#D9D6CF"),
}
CAMS = {  # scene, scale, focus point (scene coordinates), label
    "A": ("front", 1.55, (960, 575), "CAM A  front, medium shot"),
    "B": ("side", 1.45, (1120, 560), "CAM B  three-quarter, tighter"),
    "C": ("front", 1.0, (960, 540), "CAM C  wide"),
    "D": ("front", 2.6, (960, 505), "CAM D  close-up"),
}


def room(c, side):
    """Back wall, shelf, picture, lamp, plant. The side view moves the set and shows the corner of the room."""
    dx = -260 if side else 0
    s = [f'<rect width="1920" height="1080" fill="{c["wall"]}"/>',
         f'<rect y="0" width="1920" height="110" fill="{c["wall2"]}"/>',
         f'<rect y="250" width="1920" height="4" fill="{c["accent"]}" opacity=".55"/>']
    if side:  # the side wall, seen at an angle
        s.append(f'<polygon points="0,0 330,90 330,1080 0,1080" fill="{c["side"]}"/>')
    # lamp with glow
    s.append(f'<circle cx="{230 + dx + (260 if side else 0) + 160}" cy="200" r="170" fill="{c["glow"]}" opacity="{c["glow_op"]}"/>')
    lx = 390 + (260 if side else 0) + dx
    s.append(f'<line x1="{lx}" y1="230" x2="{lx}" y2="780" stroke="{c["frame"]}" stroke-width="8"/>'
             f'<polygon points="{lx-70},230 {lx+70},230 {lx+45},160 {lx-45},160" fill="{c["lamp"]}"/>')
    # shelf with books
    sx = 520 + dx
    s.append(f'<rect x="{sx}" y="330" width="330" height="14" fill="{c["shelf"]}"/>'
             f'<rect x="{sx}" y="470" width="330" height="14" fill="{c["shelf"]}"/>')
    books = [(0, 70, "#C46A4A"), (24, 82, "#5B7DB1"), (50, 64, "#E0B04C"), (72, 76, "#6E8F6A"), (98, 58, "#8C6BB0"),
             (150, 72, "#D9D2C4"), (176, 80, "#4F5D73"), (204, 66, "#C46A4A")]
    for off, h, col in books:
        s.append(f'<rect x="{sx + 20 + off}" y="{330 - h}" width="22" height="{h}" fill="{col}"/>')
    s.append(f'<rect x="{sx + 40}" y="420" width="90" height="50" fill="{c["mug"]}" opacity=".85"/>'
             f'<circle cx="{sx + 250}" cy="440" r="30" fill="{c["leaf2"]}"/>')
    # framed picture
    px = 1300 + (120 if side else 0)
    s.append(f'<rect x="{px}" y="150" width="230" height="160" fill="{c["frame"]}"/>'
             f'<rect x="{px + 12}" y="162" width="206" height="136" fill="{c["art"]}"/>'
             f'<polygon points="{px+12},298 {px+90},210 {px+150},260 {px+190},225 {px+218},260 {px+218},298" fill="{c["leaf"]}" opacity=".7"/>')
    # plant on a stand
    gx = 1640 + (60 if side else 0)
    s.append(f'<rect x="{gx}" y="560" width="110" height="220" fill="{c["shelf"]}"/>'
             f'<polygon points="{gx+10},560 {gx+100},560 {gx+88},470 {gx+22},470" fill="{c["pot"]}"/>')
    for ex, ey, rx, ry, rot, col in [(55, 400, 26, 80, -25, "leaf"), (35, 420, 22, 70, -55, "leaf2"), (75, 410, 22, 75, 20, "leaf2"),
                                     (95, 430, 20, 60, 50, "leaf"), (55, 360, 18, 60, 5, "leaf2")]:
        s.append(f'<ellipse cx="{gx+ex}" cy="{ey}" rx="{rx}" ry="{ry}" transform="rotate({rot} {gx+ex} {ey})" fill="{c[col]}"/>')
    return "".join(s)


def person_front(c, x=960):
    k = x - 960
    P = lambda d: d  # path strings below are written for x=960 and shifted with a transform
    return f'''<g transform="translate({k},0)">
 <path d="M770 780 C772 660 830 612 895 598 L1025 598 C1090 612 1148 660 1150 780 Z" fill="{c["hoodie"]}"/>
 <path d="M880 600 C900 640 1020 640 1040 600 C1010 588 910 588 880 600 Z" fill="{c["hoodie_dk"]}"/>
 <rect x="934" y="528" width="52" height="78" rx="18" fill="{c["skin_dk"]}"/>
 <line x1="944" y1="622" x2="940" y2="690" stroke="{c["mug"]}" stroke-width="4" stroke-linecap="round"/>
 <line x1="976" y1="622" x2="980" y2="690" stroke="{c["mug"]}" stroke-width="4" stroke-linecap="round"/>
 <ellipse cx="901" cy="480" rx="11" ry="19" fill="{c["skin_dk"]}"/><ellipse cx="1019" cy="480" rx="11" ry="19" fill="{c["skin_dk"]}"/>
 <path d="M902 470 C900 420 925 398 960 398 C995 398 1020 420 1018 470 C1018 520 995 552 960 552 C925 552 902 520 902 470 Z" fill="{c["skin"]}"/>
 <path d="M898 470 C888 400 925 372 962 374 C1004 376 1030 402 1022 468 C1016 440 1000 424 990 422 C970 436 930 432 912 426 C904 440 900 452 898 470 Z" fill="{c["hair"]}"/>
 <path d="M930 455 Q942 449 952 455" stroke="{c["hair"]}" stroke-width="5" fill="none" stroke-linecap="round"/>
 <path d="M968 455 Q978 449 990 455" stroke="{c["hair"]}" stroke-width="5" fill="none" stroke-linecap="round"/>
 <ellipse cx="941" cy="472" rx="6" ry="5" fill="#2A2420"/><ellipse cx="979" cy="472" rx="6" ry="5" fill="#2A2420"/>
 <path d="M960 478 Q954 498 963 501" stroke="{c["skin_dk"]}" stroke-width="3" fill="none" stroke-linecap="round"/>
 <path d="M942 518 Q960 532 978 518" stroke="#8A4F3E" stroke-width="4" fill="none" stroke-linecap="round"/>
 <path d="M790 780 C800 730 830 715 870 730 L905 780 Z" fill="{c["hoodie_dk"]}"/>
 <path d="M1130 780 C1120 730 1090 715 1050 730 L1015 780 Z" fill="{c["hoodie_dk"]}"/>
 <ellipse cx="900" cy="782" rx="34" ry="15" fill="{c["skin"]}"/><ellipse cx="1020" cy="782" rx="34" ry="15" fill="{c["skin"]}"/>
</g>'''


def person_side(c, x=1150):
    """Three-quarter: turned towards the left of the frame (towards camera A), the far ear hidden."""
    k = x - 1150
    return f'''<g transform="translate({k},0)">
 <path d="M960 780 C968 670 1030 616 1095 600 L1215 600 C1295 612 1360 668 1372 780 Z" fill="{c["hoodie"]}"/>
 <path d="M1080 604 C1100 640 1210 642 1232 604 C1200 592 1110 592 1080 604 Z" fill="{c["hoodie_dk"]}"/>
 <rect x="1128" y="528" width="52" height="80" rx="18" fill="{c["skin_dk"]}"/>
 <line x1="1120" y1="624" x2="1114" y2="690" stroke="{c["mug"]}" stroke-width="4" stroke-linecap="round"/>
 <ellipse cx="1204" cy="482" rx="12" ry="20" fill="{c["skin_dk"]}"/>
 <path d="M1100 470 C1098 420 1122 398 1155 398 C1190 398 1208 422 1208 470 C1208 522 1186 552 1150 552 C1118 552 1100 520 1100 470 Z" fill="{c["skin"]}"/>
 <path d="M1104 478 L1090 500 Q1092 506 1104 506 Z" fill="{c["skin"]}"/>
 <path d="M1098 466 C1090 400 1128 372 1162 374 C1204 378 1222 410 1214 476 C1210 452 1200 436 1190 430 C1168 440 1130 434 1112 426 C1104 440 1100 452 1098 466 Z" fill="{c["hair"]}"/>
 <path d="M1116 455 Q1126 450 1135 455" stroke="{c["hair"]}" stroke-width="5" fill="none" stroke-linecap="round"/>
 <path d="M1150 455 Q1162 449 1174 455" stroke="{c["hair"]}" stroke-width="5" fill="none" stroke-linecap="round"/>
 <ellipse cx="1125" cy="472" rx="5" ry="5" fill="#2A2420"/><ellipse cx="1162" cy="472" rx="6" ry="5" fill="#2A2420"/>
 <path d="M1116 520 Q1132 531 1148 520" stroke="#8A4F3E" stroke-width="4" fill="none" stroke-linecap="round"/>
 <path d="M985 780 C995 732 1025 716 1065 730 L1100 780 Z" fill="{c["hoodie_dk"]}"/>
 <path d="M1350 780 C1340 726 1300 712 1258 728 L1222 780 Z" fill="{c["hoodie_dk"]}"/>
 <ellipse cx="1090" cy="782" rx="32" ry="14" fill="{c["skin"]}"/><ellipse cx="1232" cy="782" rx="36" ry="15" fill="{c["skin"]}"/>
</g>'''


def desk(c, side):
    lx = 1260 if not side else 760
    return (f'<rect x="{lx}" y="680" width="190" height="100" rx="6" fill="{c["laptop"]}"/>'
            f'<circle cx="{lx + 95}" cy="728" r="10" fill="{c["mug"]}" opacity=".7"/>'
            f'<rect y="772" width="1920" height="308" fill="{c["wood"]}"/>'
            f'<rect y="772" width="1920" height="16" fill="{c["wood_top"]}"/>'
            f'<rect x="{560 if not side else 1500}" y="712" width="56" height="64" rx="8" fill="{c["mug"]}"/>'
            f'<path d="M{616 if not side else 1556} 726 q24 4 0 34" stroke="{c["mug"]}" stroke-width="8" fill="none"/>')


def svg(cam, look):
    c = LOOKS[look]
    scene, scale, (fx, fy), label = CAMS[cam]
    side = scene == "side"
    body = room(c, side) + (person_side(c) if side else person_front(c)) + desk(c, side)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080" viewBox="0 0 1920 1080">
<g transform="translate(960 540) scale({scale}) translate({-fx} {-fy})">{body}</g>
<text x="60" y="985" font-family="Arial, Helvetica" font-weight="700" font-size="44" fill="{c["text"]}" opacity=".85">{label}</text>
<text x="60" y="1030" font-family="Arial, Helvetica" font-size="28" fill="{c["text"]}" opacity=".6">placeholder (no avatar yet)</text>
</svg>'''


def render(cam, look, out):
    with tempfile.TemporaryDirectory() as d:
        html = os.path.join(d, "p.html")
        png = os.path.join(d, "p.png")
        open(html, "w").write(f'<html><body style="margin:0;overflow:hidden">{svg(cam, look)}</body></html>')
        subprocess.run([_find_chrome(), "--headless=new", "--disable-gpu", "--hide-scrollbars", "--window-size=1920,1080",
                        f"--screenshot={png}", f"file://{html}"], capture_output=True)
        if not os.path.exists(png):
            sys.exit("placeholder_cams: Chrome made no screenshot (run with the sandbox off)")
        r = subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", png, "-q:v", "3", out])
        if r.returncode:
            sys.exit("placeholder_cams: ffmpeg failed")
    print(out)


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("outdir")
    a.add_argument("--cams", default="A,B")
    a.add_argument("--look", choices=list(LOOKS), default="light")
    o = a.parse_args()
    os.makedirs(o.outdir, exist_ok=True)
    for cam in [x.strip().upper() for x in o.cams.split(",") if x.strip()]:
        if cam not in CAMS:
            sys.exit(f"placeholder_cams: no preset for camera {cam} (A, B, C, D)")
        render(cam, o.look, os.path.join(o.outdir, f"cam-{cam.lower()}.jpg"))


if __name__ == "__main__":
    main()

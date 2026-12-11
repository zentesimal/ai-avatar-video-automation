#!/usr/bin/env python3
"""One .srt per short (all spoken words, short time), for uploading next to the video.
  python3 make_srt_shorts.py      (reuses the words and segments of make_shorts.py)
One line per cue, 42 characters at most, ends at sentence ends, commas past 20 characters or pauses over 0.5 s."""
import os, re, sys
__file__ = os.path.abspath(__file__)
src = open(os.path.join(os.path.dirname(__file__), "make_shorts.py")).read().split('if __name__')[0]
exec(src)

f = lambda t: f"{int(t // 3600):02d}:{int(t % 3600 // 60):02d}:{int(t % 60):02d},{int(round(t % 1 * 1000)) % 1000:03d}"
words = words_with_punct()
for sid, cfg in SHORTS.items():
    mapped, off = [], 0.0
    for a, b, _ in cfg["segs"]:
        mapped += [(t, s - a + off, e - a + off) for t, s, e in words if s >= a and e <= b + 0.05]
        off += b - a
    phrases, cur = [], []
    for k, w in enumerate(mapped):
        cur.append(w)
        txt = " ".join(x[0] for x in cur); nxt = mapped[k + 1][1] if k + 1 < len(mapped) else None
        if (re.search(r"[.?!]$", w[0]) and not w[0].endswith("...")) or (w[0].endswith((",", ":", "...")) and len(txt) >= 20) \
                or (nxt is not None and nxt - w[2] > 0.5):
            phrases.append(cur); cur = []
    if cur:
        phrases.append(cur)
    cues = []
    for ph in phrases:
        total = len(" ".join(x[0] for x in ph)); n = -(-total // 42)
        if n <= 1:
            cues.append(ph); continue
        target, chunk = total / n, []
        for w in ph:
            if chunk and len(" ".join(x[0] for x in chunk)) + 1 + len(w[0]) / 2 > target:
                cues.append(chunk); chunk = []
            chunk.append(w)
        cues.append(chunk)
    out = []
    for n, c in enumerate(cues):
        st, en = c[0][1], min(c[-1][2] + 0.25, off)
        if n + 1 < len(cues):
            en = min(en, cues[n + 1][0][1] - 0.02)
        out.append(f"{n + 1}\n{f(st)} --> {f(en)}\n{' '.join(x[0].strip(chr(34)) for x in c)}\n")
    p = f"{HERE}/{sid}.srt"
    open(p, "w").write("\n".join(out))
    print(p, len(cues), "cues")

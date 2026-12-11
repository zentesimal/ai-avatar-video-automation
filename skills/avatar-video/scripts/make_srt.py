#!/usr/bin/env python3
"""Subtitles (.srt) for social uploads, from the HeyGen script and the voice's word timestamps.

  make_srt.py SCRIPT.txt TS.json OUT.srt [--max 42] [--offset 0]

Punctuation comes from SCRIPT.txt (blocks separated by [pause]); times from TS.json.
One line per cue, at most --max characters; a cue ends at a sentence end, at a comma once it has
20+ characters, or at a pause over 0.5 s. --offset shifts everything (if the edit doesn't start at the voice).
"""
import argparse, json, re

ap = argparse.ArgumentParser(); ap.add_argument("script"); ap.add_argument("ts"); ap.add_argument("out")
ap.add_argument("--max", type=int, default=42); ap.add_argument("--offset", type=float, default=0.0)
o = ap.parse_args()
norm = lambda s: re.sub(r"[^a-z0-9']", "", s.lower().replace("’", "'"))
toks = [t for t in open(o.script).read().replace("[pause]", " ").split() if norm(t)]
ts = [w for w in json.load(open(o.ts)) if norm(w["text"])]
words, i = [], 0
for t in toks:                      # attach script punctuation to timed words
    j = i
    while j < min(i + 4, len(ts)) and norm(ts[j]["text"]) != norm(t):
        j += 1
    if j < len(ts) and norm(ts[j]["text"]) == norm(t):
        i = j
    if i >= len(ts):
        break
    words.append((t, ts[i]["start_time"], ts[i]["end_time"])); i += 1
print(f"aligned {len(words)} of {len(toks)} script words ({len(ts)} timed)")

phrases, cur = [], []
for k, w in enumerate(words):
    cur.append(w)
    txt = " ".join(x[0] for x in cur); nxt = words[k + 1][1] if k + 1 < len(words) else None
    if (re.search(r"[.?!]$", w[0]) and not w[0].endswith("...")) or (w[0].endswith((",", ":", "...")) and len(txt) >= 20) \
            or (nxt is not None and nxt - w[2] > 0.5):
        phrases.append(cur); cur = []
if cur:
    phrases.append(cur)
cues = []
for ph in phrases:                  # split long phrases into even chunks, no orphan words
    total = len(" ".join(x[0] for x in ph)); n = -(-total // o.max)
    if n <= 1:
        cues.append(ph); continue
    target, chunk = total / n, []
    for w in ph:
        if chunk and len(" ".join(x[0] for x in chunk)) + 1 + len(w[0]) / 2 > target:
            cues.append(chunk); chunk = []
        chunk.append(w)
    cues.append(chunk)

f = lambda t: f"{int(t // 3600):02d}:{int(t % 3600 // 60):02d}:{int(t % 60):02d},{int(round(t % 1 * 1000)) % 1000:03d}"
out = []
for n, c in enumerate(cues):
    st = c[0][1] + o.offset
    en = c[-1][2] + 0.25 + o.offset
    if n + 1 < len(cues):
        en = min(en, cues[n + 1][0][1] + o.offset - 0.02)
    en = max(en, st + 0.8) if n + 1 == len(cues) or cues[n + 1][0][1] + o.offset - 0.02 >= st + 0.8 else en
    out.append(f"{n + 1}\n{f(st)} --> {f(en)}\n{' '.join(x[0] for x in c)}\n")
open(o.out, "w").write("\n".join(out))
print(f"{o.out}: {len(cues)} cues")

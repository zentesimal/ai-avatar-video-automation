#!/usr/bin/env python3
"""Script with times per sentence, from the voice's word timestamps (for re-recording the voice
in AI Studio, or for planning cuts and graphics).

  timed_script.py SCRIPT.txt TS.json OUT.md

SCRIPT.txt is the HeyGen script: blocks separated by [pause]. Every sentence gets start, end and the
silence before it; gaps over 0.6 s are in bold (intended pauses to keep).
"""
import json, re, sys

script, tsf, out = sys.argv[1:4]
ts = [w for w in json.load(open(tsf)) if w["text"].strip() and w["text"] != "pause" and not w["text"].startswith("<")]
blocks = [b.strip() for b in re.split(r"\n?\[pause\]\n?", open(script).read()) if b.strip()]
norm = lambda s: re.sub(r"[^a-z0-9']", "", s.lower().replace("’", "'"))
f = lambda t: f"{int(t // 60)}:{t % 60:05.2f}"
i, prev, res = 0, None, []
for b in blocks:
    rows = []
    for s in [s.strip() for s in re.findall(r".+?(?:[.?!]+(?=\s|$)|$)", b.replace("\n", " ")) if s.strip()]:
        st = en = None
        for w in [w for w in s.split() if norm(w)]:
            j = i
            while j < len(ts) and norm(ts[j]["text"]) != norm(w) and j < i + 3:
                j += 1
            if j < len(ts) and norm(ts[j]["text"]) == norm(w):
                i = j
            if i >= len(ts):
                break
            st = ts[i]["start_time"] if st is None else st
            en = ts[i]["end_time"]; i += 1
        if st is None:
            continue
        rows.append((st, en, None if prev is None else st - prev, s)); prev = en
    res.append(rows)
print(f"aligned {i} of {len(ts)} words")
L = ["# Timed script", "", "**Gap** is the silence before the sentence; gaps over 0.6 s are in bold (pauses worth keeping).", ""]
for k, rows in enumerate(res, 1):
    if not rows:
        continue
    L += [f"## Block {k}  ({f(rows[0][0])} to {f(rows[-1][1])}, {rows[-1][1] - rows[0][0]:.1f} s)", "", "| Start | End | Gap | Sentence |", "|---|---|---|---|"]
    for st, en, g, s in rows:
        gs = "" if g is None else (f"**{g:.2f}**" if g > 0.6 else f"{g:.2f}")
        L.append(f"| {f(st)} | {f(en)} | {gs} | {s} |")
    L.append("")
open(out, "w").write("\n".join(L))
print(out)

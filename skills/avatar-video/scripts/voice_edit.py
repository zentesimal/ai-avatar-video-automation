#!/usr/bin/env python3
"""Edit the approved voice without regenerating all of it, keeping its word timestamps in step.

  insert-silence  Add a pause:            voice_edit.py insert-silence VOICE.wav TS.json --at 84.29 --dur 1.2
  replace         Swap one stretch for a  voice_edit.py replace VOICE.wav TS.json --from 84.30 --to 101.70 \
                  newly generated block:      --block new.wav --block-ts new.json --block-from 0.25 --block-to 18.95

Both write VOICE.wav and TS.json in place after copying the originals to voices/<name>-before-<tag>.*
(pass --tag). Cut points snap to the quietest 10 ms within +-0.2 s (--no-snap to keep them).
`replace` matches the block's loudness to the stretch it replaces (EBU R128) and fades 10 ms at each join.
Needs ffmpeg. No numpy.
"""
import argparse, array, json, os, re, shutil, subprocess, sys, tempfile, wave


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.exit(r.stderr[-2000:])
    return r.stderr

def info(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=sample_rate,channels", "-show_entries", "format=duration",
                          "-of", "csv=p=0", path], capture_output=True, text=True).stdout.split()
    sr, ch = out[0].split(",")
    return int(sr), int(ch), float(out[-1])

def lufs(path, a=None, b=None):
    cmd = ["ffmpeg", "-nostats", "-i", path]
    if a is not None:
        cmd += ["-af", f"atrim={a}:{b},ebur128"]
    else:
        cmd += ["-af", "ebur128"]
    err = run(cmd + ["-f", "null", "-"])
    m = re.findall(r"I:\s+(-?[\d.]+) LUFS", err)
    return float(m[-1])

def snap(path, t, win=0.2):
    """Quietest 10 ms window around t."""
    with tempfile.TemporaryDirectory() as d:
        raw = f"{d}/x.wav"
        run(["ffmpeg", "-y", "-ss", str(max(t - win, 0)), "-t", str(2 * win), "-i", path, "-ac", "1", "-ar", "16000", "-sample_fmt", "s16", raw])
        w = wave.open(raw); n = w.getnframes(); a = array.array("h", w.readframes(n)); w.close()
    step = 160; best, bt = None, t
    for k in range(0, len(a) - step, step // 2):
        e = sum(abs(x) for x in a[k:k + step])
        if best is None or e < best:
            best, bt = e, max(t - win, 0) + (k + step / 2) / 16000
    return round(bt, 3)

def backup(voice, ts, tag):
    d = os.path.join(os.path.dirname(os.path.abspath(voice)), "voices"); os.makedirs(d, exist_ok=True)
    base = os.path.splitext(os.path.basename(voice))[0]
    shutil.copy(voice, f"{d}/{base}-before-{tag}.wav"); shutil.copy(ts, f"{d}/{base}-before-{tag}-timestamps.json")
    print(f"backup: {d}/{base}-before-{tag}.*")

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["insert-silence", "replace"]); ap.add_argument("voice"); ap.add_argument("ts")
    ap.add_argument("--at", type=float); ap.add_argument("--dur", type=float)
    ap.add_argument("--from", dest="a", type=float); ap.add_argument("--to", dest="b", type=float)
    ap.add_argument("--block"); ap.add_argument("--block-ts"); ap.add_argument("--block-from", type=float, default=0.0); ap.add_argument("--block-to", type=float)
    ap.add_argument("--tag", default="edit"); ap.add_argument("--no-snap", action="store_true")
    o = ap.parse_args()
    sr, ch, total = info(o.voice)
    words = json.load(open(o.ts))
    fmt = ["-ar", str(sr), "-ac", str(ch)]
    with tempfile.TemporaryDirectory() as d:
        out = f"{d}/out.wav"
        if o.cmd == "insert-silence":
            t = o.at if o.no_snap else snap(o.voice, o.at)
            run(["ffmpeg", "-y", "-i", o.voice, "-f", "lavfi", "-t", str(o.dur), "-i", f"anullsrc=r={sr}:cl={'mono' if ch == 1 else 'stereo'}",
                 "-filter_complex", f"[0]atrim=0:{t},asetpts=N/SR/TB[a];[0]atrim={t},asetpts=N/SR/TB[c];[a][1][c]concat=n=3:v=0:a=1", *fmt, out])
            new = [dict(w, start_time=round(w["start_time"] + (o.dur if w["start_time"] >= t else 0), 4),
                        end_time=round(w["end_time"] + (o.dur if w["start_time"] >= t else 0), 4)) for w in words]
            print(f"silence of {o.dur} s inserted at {t}")
        else:
            a = o.a if o.no_snap else snap(o.voice, o.a); b = o.b if o.no_snap else snap(o.voice, o.b)
            bsr, bch, btot = info(o.block)
            ba = o.block_from if o.no_snap else snap(o.block, o.block_from)
            bb = (o.block_to if o.block_to is not None else btot)
            bb = bb if o.no_snap or o.block_to is None else snap(o.block, bb)
            gain = round(lufs(o.voice, a, b) - lufs(o.block, ba, bb), 2)
            run(["ffmpeg", "-y", "-i", o.voice, "-i", o.block, "-filter_complex",
                 f"[0]atrim=0:{a},asetpts=N/SR/TB,afade=t=out:st={a-0.01}:d=0.01[x];"
                 f"[1]atrim={ba}:{bb},asetpts=N/SR/TB,aresample={sr},aformat=channel_layouts={'mono' if ch == 1 else 'stereo'},volume={gain}dB,"
                 f"afade=t=in:d=0.01,afade=t=out:st={bb-ba-0.01}:d=0.01[y];"
                 f"[0]atrim={b},asetpts=N/SR/TB,afade=t=in:d=0.01[z];[x][y][z]concat=n=3:v=0:a=1", *fmt, out])
            bw = json.load(open(o.block_ts)) if o.block_ts else []
            shift_in, shift_after = a - ba, (bb - ba) - (b - a)
            new = [w for w in words if w["end_time"] <= a]
            new += [dict(w, start_time=round(w["start_time"] + shift_in, 4), end_time=round(w["end_time"] + shift_in, 4))
                    for w in bw if w["start_time"] >= ba - 0.02 and w["end_time"] <= bb + 0.02]
            new += [dict(w, start_time=round(w["start_time"] + shift_after, 4), end_time=round(w["end_time"] + shift_after, 4))
                    for w in words if w["start_time"] >= b]
            print(f"replaced {a}-{b} with block {ba}-{bb} ({gain:+} dB); everything after moves {shift_after:+.3f} s")
        backup(o.voice, o.ts, o.tag)
        shutil.copy(out, o.voice)
    json.dump(new, open(o.ts, "w"))
    print(f"{o.voice}: {info(o.voice)[2]:.3f} s, {len(new)} timestamps")

if __name__ == "__main__":
    main()

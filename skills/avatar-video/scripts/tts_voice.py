#!/usr/bin/env python3
"""Step 3 with a voice outside HeyGen: ElevenLabs or Fish Audio.

Writes the same two files HeyGen's create_speech_without_player gives, so steps 4 to 10 work unchanged:
  voice.wav               the voice, 48 kHz mono
  voice-timestamps.json   one entry per word: [{"text", "start_time", "end_time"}, ...]

Usage:
  tts_voice.py elevenlabs SCRIPT.txt OUTDIR --voice <voice id> [--model eleven_v4] [--speed 0.94]
  tts_voice.py fish       SCRIPT.txt OUTDIR --voice <reference id> [--model s1] [--speed 0.94] [--align whisper|elevenlabs]
  tts_voice.py align      AUDIO      SCRIPT.txt OUTDIR [--align whisper|elevenlabs]   # timestamps for a take you already have
  tts_voice.py voices     elevenlabs|fish                                             # list the voices on the account
  tts_voice.py clone      NAME SAMPLE [SAMPLE...] [--description "..."]              # ElevenLabs instant clone of YOUR voice

With a secrets manager that injects keys into the environment, put its command before python3 (the profile's keys.run_prefix).

Keys come from the environment, or from a .env in OUTDIR, the current folder or any parent:
ELEVENLABS_API_KEY, FISH_API_KEY. They are never printed. Nothing else is needed beyond Python 3 and ffmpeg;
--align whisper needs faster-whisper (pip install faster-whisper).

ElevenLabs returns character times with the audio, so the words come straight from them. Fish returns audio only,
so its words are timed afterwards: with faster-whisper on this machine (free) or ElevenLabs forced alignment (its key).
Either way the words written are the script's own words, matched to what was heard, so make_srt.py and
timed_script.py line up with the script.
"""
import argparse
import base64
import difflib
import json
import os
import re
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
import uuid

# A proxy or secrets manager can set ELEVENLABS_BASE_URL (and its own token as ELEVENLABS_API_KEY) to route the calls.
EL = os.environ.get("ELEVENLABS_BASE_URL", "https://api.elevenlabs.io").rstrip("/") + "/v1"
FISH = "https://api.fish.audio"
CHUNK = 2500  # characters per request; long scripts go in paragraph chunks


# ---------- keys ----------
def _dotenv_dirs(outdir):
    seen, dirs = set(), []
    for start in filter(None, [outdir, os.getcwd()]):
        d = os.path.abspath(start)
        while True:
            for cand in (d, os.path.join(d, "blog")):
                if cand not in seen:
                    seen.add(cand)
                    dirs.append(cand)
            parent = os.path.dirname(d)
            if parent == d:
                break
            d = parent
    return dirs


def key(name, outdir=None):
    if os.environ.get(name):
        return os.environ[name]
    for d in _dotenv_dirs(outdir):
        f = os.path.join(d, ".env")
        if os.path.isfile(f):
            for line in open(f, encoding="utf-8", errors="ignore"):
                m = re.match(rf"\s*(?:export\s+)?{name}\s*=\s*(.*)", line)
                if m:
                    v = m.group(1).strip().strip("'\"")
                    if v and v != "osh-managed":
                        return v
    sys.exit(
        f"tts_voice: {name} is not set. Add it yourself to the environment or to the repo's .env "
        f"(never paste it in the chat), then run this again."
    )


# ---------- http ----------
def http(url, headers, body=None, raw=False):
    data = None
    if body is not None:
        data = body if isinstance(body, bytes) else json.dumps(body).encode()
    req = urllib.request.Request(url, data=data, headers=headers, method="POST" if data else "GET")
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            out = r.read()
    except urllib.error.HTTPError as e:
        msg = e.read()[:400].decode(errors="ignore")
        hint = " (the key was rejected)" if e.code in (401, 403) else ""
        sys.exit(f"tts_voice: {url.split('?')[0]} answered {e.code}{hint}: {msg}")
    except urllib.error.URLError as e:
        sys.exit(f"tts_voice: can't reach {url.split('/')[2]} ({e.reason})")
    return out if raw else json.loads(out)


def multipart(fields, files):
    b = uuid.uuid4().hex
    parts = []
    for k, v in fields.items():
        parts.append(f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode())
    for k, (fname, data, ctype) in files.items():
        parts.append(
            f'--{b}\r\nContent-Disposition: form-data; name="{k}"; filename="{fname}"\r\nContent-Type: {ctype}\r\n\r\n'.encode()
            + data
            + b"\r\n"
        )
    parts.append(f"--{b}--\r\n".encode())
    return b"".join(parts), f"multipart/form-data; boundary={b}"


# ---------- text ----------
def read_script(path):
    """The script as HeyGen gets it: blank lines split paragraphs; [tags] and <break> marks are left for the voice."""
    text = open(path, encoding="utf-8").read().strip()
    text = re.sub(r"\[pause\]", "\n\n", text, flags=re.I)  # script-voice.txt marks blocks with [pause]
    paras = [re.sub(r"\s+", " ", p).strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    return paras


def chunks(paras, limit=CHUNK):
    out, cur = [], ""
    for p in paras:
        if cur and len(cur) + len(p) + 2 > limit:
            out.append(cur)
            cur = p
        else:
            cur = f"{cur}\n\n{p}" if cur else p
    if cur:
        out.append(cur)
    return out


def spoken_words(text):
    """Words as the subtitles and timed script see them: audio tags like [warm] and SSML marks dropped."""
    text = re.sub(r"\[[^\]]*\]|<[^>]*>", " ", text)
    return text.split()


def norm(w):
    return re.sub(r"[^\w']", "", w.lower())


# ---------- audio ----------
def ffmpeg(*args):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *args])
    if r.returncode:
        sys.exit("tts_voice: ffmpeg failed")


def duration(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
        capture_output=True, text=True,
    ).stdout.strip()
    return float(out or 0)


def concat_wavs(paths, out):
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as f:
        for p in paths:
            f.write(f"file '{p}'\n")
        lst = f.name
    ffmpeg("-f", "concat", "-safe", "0", "-i", lst, "-ar", "48000", "-ac", "1", out)
    os.unlink(lst)


# ---------- ElevenLabs ----------
def el_words_from_alignment(al, offset):
    chars, st, en = al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]
    words, cur, s, e, in_tag = [], "", None, None, None
    for c, a, b in zip(chars, st, en):
        if in_tag:  # skip [audio tags] and <marks> the voice doesn't say
            if c == in_tag:
                in_tag = None
            continue
        if c in "[<":
            in_tag = "]" if c == "[" else ">"
            continue
        if c.isspace():
            if cur:
                words.append({"text": cur, "start_time": round(s + offset, 3), "end_time": round(e + offset, 3)})
            cur, s = "", None
            continue
        if s is None:
            s = a
        cur, e = cur + c, b
    if cur:
        words.append({"text": cur, "start_time": round(s + offset, 3), "end_time": round(e + offset, 3)})
    return words


def elevenlabs(o, tmp):
    k = key("ELEVENLABS_API_KEY", o.outdir)
    parts = chunks(read_script(o.script))
    wavs, words, offset = [], [], 0.0
    for i, text in enumerate(parts):
        body = {"text": text, "model_id": o.model or "eleven_v4", "voice_settings": {"speed": o.speed}}
        if i > 0:
            body["previous_text"] = parts[i - 1][-1000:]
        if i + 1 < len(parts):
            body["next_text"] = parts[i + 1][:1000]
        r = http(
            f"{EL}/text-to-speech/{o.voice}/with-timestamps?output_format=pcm_24000",
            {"xi-api-key": k, "Content-Type": "application/json"},
            body,
        )
        pcm = os.path.join(tmp, f"p{i}.pcm")
        wav = os.path.join(tmp, f"p{i}.wav")
        open(pcm, "wb").write(base64.b64decode(r["audio_base64"]))
        ffmpeg("-f", "s16le", "-ar", "24000", "-ac", "1", "-i", pcm, wav)
        words += el_words_from_alignment(r.get("alignment") or r["normalized_alignment"], offset)
        offset += duration(wav)
        wavs.append(wav)
        print(f"  chunk {i + 1}/{len(parts)}: {duration(wav):.1f} s", file=sys.stderr)
    return wavs, words


def el_forced_alignment(audio, script_text, outdir):
    k = key("ELEVENLABS_API_KEY", outdir)
    body, ctype = multipart(
        {"text": " ".join(spoken_words(script_text))},
        {"file": (os.path.basename(audio), open(audio, "rb").read(), "audio/wav")},
    )
    r = http(f"{EL}/forced-alignment", {"xi-api-key": k, "Content-Type": ctype}, body)
    return [{"text": w["text"], "start_time": w["start"], "end_time": w["end"]} for w in r["words"] if w["text"].strip()]


# ---------- Fish Audio ----------
def fish(o, tmp):
    k = key("FISH_API_KEY", o.outdir)
    parts = chunks(read_script(o.script))
    wavs = []
    for i, text in enumerate(parts):
        text = re.sub(r"\s+", " ", re.sub(r"<[^>]*>|\[[^\]]*\]", " ", text))  # Fish would read [tags] and SSML aloud
        body = {
            "text": text,
            "reference_id": o.voice,
            "format": "wav",
            "sample_rate": 44100,
            "latency": "normal",
            "prosody": {"speed": o.speed, "volume": 0},
        }
        data = http(
            f"{FISH}/v1/tts",
            {"Authorization": f"Bearer {k}", "Content-Type": "application/json", "model": o.model or "s1"},
            body,
            raw=True,
        )
        raw = os.path.join(tmp, f"f{i}.wav")
        wav = os.path.join(tmp, f"p{i}.wav")
        open(raw, "wb").write(data)
        ffmpeg("-i", raw, "-ar", "48000", "-ac", "1", wav)
        wavs.append(wav)
        print(f"  chunk {i + 1}/{len(parts)}: {duration(wav):.1f} s", file=sys.stderr)
    return wavs, None



def pcm16k(f):
    """The audio as 16 kHz mono floats, decoded by ffmpeg (faster-whisper's own decoder breaks with some PyAV versions)."""
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", f, "-vn", "-ac", "1", "-ar", "16000", "-f", "s16le", "-"],
                         capture_output=True).stdout
    return np.frombuffer(raw, dtype="<i2").astype(np.float32) / 32768.0


# ---------- alignment for audio without times ----------
def whisper_words(audio, lang):
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        sys.exit(
            "tts_voice: --align whisper needs faster-whisper (pip install faster-whisper), "
            "or use --align elevenlabs if ELEVENLABS_API_KEY is set"
        )
    model = WhisperModel(os.environ.get("WHISPER_MODEL", "small"), device="cpu", compute_type="int8")
    segs, _ = model.transcribe(pcm16k(audio), language=lang, word_timestamps=True, vad_filter=False)
    return [
        {"text": w.word.strip(), "start_time": round(w.start, 3), "end_time": round(w.end, 3)}
        for s in segs for w in (s.words or []) if w.word.strip()
    ]


def onto_script(script_words, heard):
    """Gives every script word a time from the heard words; words with no match get times between their neighbours."""
    a = [norm(w) for w in script_words]
    b = [norm(w["text"]) for w in heard]
    times = [None] * len(script_words)
    for blk in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
        for j in range(blk.size):
            h = heard[blk.b + j]
            times[blk.a + j] = (h["start_time"], h["end_time"])
    known = [i for i, t in enumerate(times) if t]
    if not known:
        sys.exit("tts_voice: none of the heard words match the script; is it the right audio?")
    for i, t in enumerate(times):
        if t:
            continue
        prev = max((j for j in known if j < i), default=None)
        nxt = min((j for j in known if j > i), default=None)
        lo = times[prev][1] if prev is not None else 0.0
        hi = times[nxt][0] if nxt is not None else lo + 0.3
        n0 = prev if prev is not None else -1
        n1 = nxt if nxt is not None else len(times)
        step = (hi - lo) / (n1 - n0)
        times[i] = (round(lo + step * (i - n0 - 1), 3), round(lo + step * (i - n0), 3))
    matched = len(known) / len(script_words)
    if matched < 0.85:
        print(f"  warning: only {matched:.0%} of the script words were heard; check the take", file=sys.stderr)
    return [{"text": w, "start_time": t[0], "end_time": t[1]} for w, t in zip(script_words, times)]


def align(audio, script_path, how, outdir, lang):
    script_text = open(script_path, encoding="utf-8").read()
    words = spoken_words(script_text)
    heard = el_forced_alignment(audio, script_text, outdir) if how == "elevenlabs" else whisper_words(audio, lang)
    return onto_script(words, heard)


# ---------- voices ----------
def list_voices(provider):
    if provider == "elevenlabs":
        r = http(f"{EL}/voices", {"xi-api-key": key("ELEVENLABS_API_KEY")})
        for v in r.get("voices", []):
            print(f"{v['voice_id']}  {v['name']}  ({v.get('category', '')})")
    else:
        r = http(f"{FISH}/model?self=true&page_size=100", {"Authorization": f"Bearer {key('FISH_API_KEY')}"})
        for v in r.get("items", []):
            print(f"{v['_id']}  {v.get('title', '')}  ({v.get('state', '')})")


# ---------- clone ----------
def clone(o):
    """Instant voice clone on the user's own ElevenLabs account. Only for the user's own voice, with their go-ahead."""
    k = key("ELEVENLABS_API_KEY")
    files = {}
    for i, f in enumerate(o.samples):
        total = duration(f)
        if total < 30:
            print(f"  warning: {f} is only {total:.0f} s; 1 to 3 minutes of clean speech clones better", file=sys.stderr)
        with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as t:
            mp3 = t.name
        ffmpeg("-i", f, "-t", "300", "-ac", "1", "-ar", "44100", "-b:a", "192k", mp3)
        files[f"files{i}"] = (f"sample{i}.mp3", open(mp3, "rb").read(), "audio/mpeg")
        os.unlink(mp3)
    # the API expects every file under the same field name, "files"
    body, ctype = multipart({"name": o.name, "description": o.description or "", "remove_background_noise": "true"}, {})
    b = ctype.split("boundary=")[1]
    head = body[: -len(f"--{b}--\r\n")]
    parts = b"".join(
        f'--{b}\r\nContent-Disposition: form-data; name="files"; filename="{fn}"\r\nContent-Type: {ct}\r\n\r\n'.encode() + data + b"\r\n"
        for fn, data, ct in files.values()
    )
    r = http(f"{EL}/voices/add", {"xi-api-key": k, "Content-Type": ctype}, head + parts + f"--{b}--\r\n".encode())
    print(f"voice id: {r['voice_id']}  (name: {o.name})")


# ---------- main ----------
def write(outdir, wav_parts, words):
    os.makedirs(outdir, exist_ok=True)
    out_wav = os.path.join(outdir, "voice.wav")
    concat_wavs(wav_parts, out_wav)
    json.dump(words, open(os.path.join(outdir, "voice-timestamps.json"), "w"), ensure_ascii=False, indent=1)
    print(f"voice.wav {duration(out_wav):.1f} s, {len(words)} words -> {outdir}")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    for name in ("elevenlabs", "fish"):
        s = sub.add_parser(name)
        s.add_argument("script")
        s.add_argument("outdir")
        s.add_argument("--voice", required=True, help="the cloned voice's id on that provider")
        s.add_argument("--model")
        s.add_argument("--speed", type=float, default=0.94)
        s.add_argument("--lang", default="en")
        if name == "fish":
            s.add_argument("--align", choices=["whisper", "elevenlabs"], default="whisper")
    s = sub.add_parser("align")
    s.add_argument("audio")
    s.add_argument("script")
    s.add_argument("outdir")
    s.add_argument("--align", choices=["whisper", "elevenlabs"], default="whisper")
    s.add_argument("--lang", default="en")
    s = sub.add_parser("clone")
    s.add_argument("name")
    s.add_argument("samples", nargs="+")
    s.add_argument("--description")
    s = sub.add_parser("voices")
    s.add_argument("provider", choices=["elevenlabs", "fish"])
    o = p.parse_args()

    if o.cmd == "voices":
        return list_voices(o.provider)
    if o.cmd == "clone":
        return clone(o)
    with tempfile.TemporaryDirectory() as tmp:
        if o.cmd == "align":
            wav = os.path.join(tmp, "a.wav")
            ffmpeg("-i", o.audio, "-ar", "48000", "-ac", "1", wav)
            return write(o.outdir, [wav], align(wav, o.script, o.align, o.outdir, o.lang))
        if o.cmd == "elevenlabs":
            wavs, words = elevenlabs(o, tmp)
        else:
            wavs, _ = fish(o, tmp)
            whole = os.path.join(tmp, "whole.wav")
            concat_wavs(wavs, whole)
            words = align(whole, o.script, o.align, o.outdir, o.lang)
            wavs = [whole]
        write(o.outdir, wavs, words)


if __name__ == "__main__":
    main()

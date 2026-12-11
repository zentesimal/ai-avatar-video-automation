# Contributing

Maintained by [Zentesimal](https://zentesimal.com/?utm_source=github&utm_medium=oss&utm_campaign=ai-avatar-video-automation). Issues and pull requests are welcome; we read every one, usually within a week.

## Run it locally

```bash
bash skills/avatar-video/scripts/new_video.sh ./my-video     # a new video folder
cd my-video/mockup && python3 gen.py                          # after adding voice.wav, voice-timestamps.json and script.md
npx hyperframes check --json && npx hyperframes render -q draft -o renders/draft.mp4
```

## Pull requests

- One change per PR, with a before and after (a frame, a short clip, a script's output) when it changes what people see or hear.
- Keep it generic: anything about one person or brand goes in the profile or `brand.json`, not the code.
- A new graphic goes in `scripts/hfvideo.py` with a row in the catalog in `SKILL.md`; a new voice provider goes in `scripts/tts_voice.py` and must write the same `voice.wav` and `voice-timestamps.json`.
- Never publish, post or spend credits without the user's yes, and no new network calls without listing them in the README's Requirements. Nothing phones home.
- Copy: plain English, no em or en dashes.

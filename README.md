# AI avatar video automation: talking-avatar videos and shorts with Claude Code

A Claude Code skill that takes you from an idea to a finished talking-avatar video (a long YouTube video, shorts, or both) with cuts between camera angles, cards, captions, real B-roll and sound, timed to the word. With or without a reference video whose format you want to copy.

Built and used by [Zentesimal](https://zentesimal.com/?utm_source=github&utm_medium=oss&utm_campaign=ai-avatar-video-automation) for our own videos. Free and MIT-licensed.

![Frames from a test edit made with the skill, with placeholder cameras before any avatar is generated](docs/preview.png)

## Quickstart

1. **Install the skill** in Claude Code:

   ```
   /plugin marketplace add zentesimal/ai-avatar-video-automation
   /plugin install ai-avatar-video-automation@ai-avatar-video-automation
   ```

   Or copy `skills/avatar-video/` into `~/.claude/skills/` (every project) or your project's `.claude/skills/`.

2. **Install the tools** once: the [HyperFrames](https://github.com/heygen-com/hyperframes) plugin for Claude Code, plus `node`, `python3` and `ffmpeg` (`brew install ffmpeg` on macOS, `sudo apt install ffmpeg` on Debian or Ubuntu, `winget install ffmpeg` on Windows).

3. **Ask**: "make a video about &lt;your topic&gt;" (or "make a short", or "make a video like this one: &lt;file or link&gt;"). The first time, it sets up your private profile with a few questions: your name, your HeyGen avatar looks, your voice, your brand colors and fonts, and your rules for every text.

## What you get

In one folder per video: the script, the voice with word timestamps, the whole edit as HyperFrames HTML you can keep changing, `CUTS.md` (every cut, graphic and sound, with why), the final MP4, subtitles, and a version per destination (YouTube upload pack with chapters and thumbnails, shorts, an X cut).

## What it does

You decide what the video says. The skill walks you through the rest, one approved step at a time:

1. **Where it goes and what you start from:** YouTube, Shorts, Reels, TikTok, X, LinkedIn; a thumbnail you already have; optionally a reference video, cut into shots and measured, to copy its format or use it as inspiration.
2. **Your script**, in the style you pick (friend chat, presentation, podcast, tutorial, storyteller, or your own).
3. **Your voice:** recorded by you, or generated with HeyGen, ElevenLabs or Fish Audio, timed word by word.
4. **The whole edit before any avatar is paid for:** cuts, cards, captions, real page captures and B-roll, music and sound effects, all generated from the word timestamps, with placeholder cameras.
5. **Only the avatar the edit needs** (HeyGen, one or more camera angles), then the render.
6. **A version for each destination:** shorts cut from the long video or planned as shorts from the start, upload packs, subtitles burned in where a platform plays muted.

Nothing is published for you: you get the files and the text, and you post them. Credits are only spent after you say yes, with the amount.

## Your profile

Everything about you lives outside the skill, in `~/.avatar-video/profile/` (or the folder in `$AVATAR_VIDEO_PROFILE`), so updating the skill never touches it:

```
~/.avatar-video/profile/
├── profile.yaml   # name, language, avatar look ids per camera, voice ids, copy rules, defaults, credit
├── brand.json     # colors and fonts of the edit
├── brands/        # other brands you switch between
└── styles.md      # script styles you added
```

The templates are in [`skills/avatar-video/template/profile/`](skills/avatar-video/template/profile/). One video can use another brand with a `brand.json` in its `mockup/` folder.

## Requirements

### Required

| What                              | Why                                                                       | Install / check                                                                |
| --------------------------------- | ------------------------------------------------------------------------- | ------------------------------------------------------------------------------ |
| Claude Code                       | runs the skill                                                            | [claude.com/claude-code](https://claude.com/claude-code)                       |
| HyperFrames plugin                | renders the HTML edit to video                                            | [github.com/heygen-com/hyperframes](https://github.com/heygen-com/hyperframes) |
| `node`, `python3`, `ffmpeg`       | scripts, audio, cuts, checks                                              | `node -v`, `python3 -V`, `ffmpeg -version`                                     |
| A HeyGen account with your avatar | the presenter (through the HeyGen MCP in Claude, or by hand in AI Studio) | [heygen.com](https://www.heygen.com); you pick the plan                        |

### Optional

| What                                                     | Turns on                                                       | Notes                                        |
| -------------------------------------------------------- | -------------------------------------------------------------- | -------------------------------------------- |
| ElevenLabs account (`ELEVENLABS_API_KEY`)                | AI voice with exact word timestamps                            | billed per character by ElevenLabs           |
| Fish Audio account (`FISH_API_KEY`)                      | AI voice                                                       | billed by Fish Audio; words are timed after  |
| `faster-whisper` (`pip install faster-whisper`)          | timing a voice you recorded yourself                           | free, runs locally; downloads its model once |
| `yt-dlp`                                                 | analysing a reference video from a link                        | free; asks you before downloading            |
| Google Chrome or Chromium (`CHROME_PATH` to point at it) | real page captures for B-roll, illustrated placeholder cameras | free; without it, use your own screenshots   |

Keys come from your environment or a `.env` file; the skill never asks for them in the chat. No account with us, no telemetry: the only network calls are the services above, when the step you approved needs them.

## Built by Zentesimal

[Zentesimal](https://zentesimal.com/?utm_source=github&utm_medium=oss&utm_campaign=ai-avatar-video-automation) builds AI agents that answer and resolve customer support conversations. We make our own videos with this skill, and the examples in [`skills/avatar-video/examples/`](skills/avatar-video/examples/) are real ones.

The descriptions the skill writes end with one credit line, `Made with ai-avatar-video-automation (open source): <link>`. Set `credit: false` in your `profile.yaml` to remove it. Nothing of ours appears in the video itself.

## License

MIT for code and docs ([`LICENSE`](LICENSE)). Bundled fonts and sound effects keep their own licences ([`THIRD_PARTY.md`](THIRD_PARTY.md)); the woodblock pops are CC BY 3.0, so credit them where you publish or swap them for your own. The Zentesimal name is a trademark and isn't covered by the MIT licence.

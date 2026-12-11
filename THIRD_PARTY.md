# Third-party assets and services

Code and docs in this repository are MIT (see `LICENSE`). These pieces keep their own licences or terms.

## Bundled

| Asset               | Where it's used                                                                 | Licence                                                                     | Source                                                 |
| ------------------- | ------------------------------------------------------------------------------- | --------------------------------------------------------------------------- | ------------------------------------------------------ |
| Fraunces (font)     | `skills/avatar-video/template/assets/fonts/Fraunces.woff2`, card titles         | SIL Open Font License 1.1 (`Fraunces-LICENSE.txt` beside it)                | https://github.com/undercasetype/Fraunces              |
| Inter (font)        | `skills/avatar-video/template/assets/fonts/Inter.woff2`, body text and captions | SIL Open Font License 1.1 (`Inter-LICENSE.txt` beside it)                   | https://github.com/rsms/inter                          |
| Woodblock pops      | `skills/avatar-video/template/assets/sfx/pop-a.mp3`, `pop-b.mp3`                | CC BY 3.0: credit "Woodblock by kwahmah_02 (CC BY 3.0)" in what you publish | https://freesound.org/people/kwahmah_02/sounds/268822/ |
| Chime and key click | `skills/avatar-video/template/assets/sfx/chime.wav`, `key.wav`                  | MIT (synthesized by `scripts/make_sfx.sh`)                                  | this repo                                              |

## Not bundled: tools and services the skill can use

You bring your own account where one is needed; their terms apply to what you make with them.

| Tool or service                                                                                          | Used for                                                  | Required?           |
| -------------------------------------------------------------------------------------------------------- | --------------------------------------------------------- | ------------------- |
| [HyperFrames](https://github.com/heygen-com/hyperframes) (Apache 2.0; Claude Code plugin or CLI)         | renders the HTML edit to video                            | yes                 |
| ffmpeg                                                                                                   | audio levels, cuts, crops, captions, checks               | yes                 |
| [HeyGen](https://www.heygen.com) (MCP or AI Studio)                                                      | the avatar cameras, and optionally the AI voice and music | yes, for the avatar |
| [ElevenLabs](https://elevenlabs.io)                                                                      | AI voice with word timestamps                             | optional            |
| [Fish Audio](https://fish.audio)                                                                         | AI voice                                                  | optional            |
| [faster-whisper](https://github.com/SYSTRAN/faster-whisper) (MIT; model weights downloaded at first use) | timing a voice you recorded yourself                      | optional            |
| [yt-dlp](https://github.com/yt-dlp/yt-dlp)                                                               | downloading a reference video by URL                      | optional            |
| Google Chrome or Chromium                                                                                | page captures for B-roll, placeholder cameras             | optional            |

Reference videos you analyse, footage and music you add, and the avatar of a real person stay under their owners' rights: only use what you're allowed to.

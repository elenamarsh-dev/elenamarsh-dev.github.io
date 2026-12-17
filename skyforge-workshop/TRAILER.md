# Trailer plan (30–90s)

Target: 45 seconds, 1080p, recorded from the live GitHub Pages build.

| Time | Shot | Caption |
|---|---|---|
| 0–4s | Title screen, islands drifting | "Skyforge Workshop" |
| 4–15s | Collection phase: catching parts, one golden part, dodging a rock | "Catch the parts. Dodge the storm." |
| 15–25s | Assembly screen: picking head/core/limb, stats changing | "Build YOUR robot." |
| 25–38s | Golem battle: Charge → critical hit → victory | "Face the Wind Golem." |
| 38–45s | Settlement grade S + URL | "Play in your browser — link below." |

## Recording method

- Option A (manual): OBS / OS screen recorder on the live page, play one full run,
  trim to the beats above. Add royalty-free chiptune BGM at low volume.
- Option B (scripted): headless Chromium (Playwright) drives the game with scripted
  inputs and records video (`recordVideo`), guaranteeing a clean golden-part catch and
  a winning battle. Preferred for reproducibility; script to be added under `tools/`
  once the Three.js renderer lands.

## Checklist before submission

- [x] Final renderer (Three.js + Tripo GLB) in place
- [x] Record + trim + captions burned in — `trailer.mp4`, 41s, 1280×720 (2026-12-17)
- [ ] Upload (YouTube unlisted or jam-preferred host) and link in submission form

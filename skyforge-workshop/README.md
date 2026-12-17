# Skyforge Workshop 🏝️🤖

A 3-minute web game built for **Tripothon S1.5 Game Jam: Chapter Zero** by Elena Marsh.

**Play:** https://elenamarsh-dev.github.io/skyforge-workshop/

## How to play

1. **Collect (90s)** — Pilot your skiff between floating islands. Catch 12 falling robot parts
   (golden parts are stronger), dodge storm rocks that damage your hull.
   Move with arrow keys / WASD, mouse drag, or on-screen buttons on mobile.
2. **Assemble** — Pick a head, a core, and a limb/tool from what you collected.
   Each part changes your robot's ATK / DEF / SPD.
3. **Challenge** — Turn-based battle against the Wind Golem: Attack, Guard, or Charge
   (next hit ×2). Win to earn a score grade from D to S.

Controls: Start / Pause / Restart / Sound toggle in the toolbar. No build step, no tracking;
Three.js is vendored locally and the 3D models lazy-load, with a Canvas fallback if WebGL fails.

## Tripo usage

All 3D models in the game were generated with **Tripo Studio** (text-to-3D, H3.5):
the airship you pilot, the windmill islands, falling parts, storm rocks, your robot
and the Wind Golem boss — 15 game-ready models plus HD concept generations, produced
with the 25,000-credit participant grant (675 credits spent, balance 24,385).
Prompts, task IDs, credit spend and screenshots are documented in
[`assets/TRIPO-EVIDENCE.md`](assets/TRIPO-EVIDENCE.md); models live in `assets/models/`
(optimized to ~300 KB each) and render via a Three.js overlay synced to the Canvas
game state. Trailer: [`trailer.mp4`](trailer.mp4) (41s).

## Tech

- HTML/CSS/JS, Canvas 2D core + Three.js GLB overlay (vendored, meshopt), WebAudio beeps.
- Responsive layout + touch controls for mobile browsers.

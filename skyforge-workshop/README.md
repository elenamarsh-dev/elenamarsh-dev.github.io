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

Controls: Start / Pause / Restart / Sound toggle in the toolbar. Fully playable offline —
the whole game is a single `index.html` with zero dependencies.

## Tripo usage

3D concept assets for the robot and floating-island workshop were generated with
**Tripo Studio** (text-to-3D) as part of the game-jam workflow; prompts, credit spend and
screenshots are documented in [`assets/TRIPO-EVIDENCE.md`](assets/TRIPO-EVIDENCE.md).
The shipped MVP renders with lightweight Canvas vector art for instant loading, using the
Tripo generations as the visual reference for the robot and island design. When the
25,000-credit participant grant arrives, the plan is to swap in the generated GLB models
via Three.js (see DEVLOG).

## Tech

- Single-file HTML/CSS/JS, Canvas 2D, WebAudio beeps, no build step, no tracking.
- Responsive layout + touch controls for mobile browsers.

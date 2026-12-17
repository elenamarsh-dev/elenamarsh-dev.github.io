# Devlog — Skyforge Workshop

*By Elena Marsh, for Tripothon S1.5 Game Jam: Chapter Zero*

## Day 1 — 2026-12-16: A workshop in the sky

I registered for the jam today and applied for the 25,000 Studio Credits grant.
While the application is under review, I didn't want to wait — the game loop had to
exist first, assets second.

**The concept** (the one I put on the application form): a floating-island workshop
where you collect drifting robot parts, assemble your own bot, and send it against the
Wind Golem that keeps scattering your inventory. Three phases, one run ≈ 3 minutes —
collect → assemble → challenge — sized for the jam's 3–5 minute playtime requirement.

**What shipped today**

- A complete, playable MVP in a single HTML file: 90-second collection phase with
  golden parts and storm-rock hazards, an assembly screen where head/core/limb choices
  actually change ATK/DEF/SPD, and a turn-based golem battle with Attack / Guard /
  Charge and an S–D grade at settlement.
- Keyboard, mouse-drag and touch controls; pause/restart; tiny WebAudio sound effects.
- Deployed on GitHub Pages so anyone can play it in the browser, no install.

**Tripo in the workflow**

I used Tripo Studio text-to-3D to generate the visual reference for the hero robot and
the floating-island workshop (prompts, credit spend and screenshots in
`assets/TRIPO-EVIDENCE.md`). The MVP renders with Canvas vector art so it loads
instantly everywhere; once the participant credits land, I'll generate the full part
set (heads, cores, limbs, golem) and swap the renderer to Three.js with the GLB models.

**Next**

1. Wait for the 25,000-credit review; then batch-generate the part library.
2. Three.js scene with the Tripo models + island diorama background.
3. Sound polish, a second golem phase, and the 30–90s trailer.
4. Submit in the January window with devlog + trailer + usage evidence.

## Day 2 — 2026-12-17: Credits landed, asset library, Three.js

The 25,000 Studio Credits grant arrived (balance 25,060, premium trial until
2027-01-29), so today was asset day.

**Batch generation.** First the Wind Golem in HD through the Studio UI — the
Generate button showed 80 credits struck through to 0, and the wallet confirmed
it: that one was free. Then I switched to game-ready settings
(face_limit 25,000, standard texture/geometry) at 45 credits per model and
generated the full part library: three heads, three cores, three limbs, storm
rock, airship, golden part, a windmill island variant, plus game versions of
the robot and the golem — 15 models, 675 credits total, balance 24,385.
Prompts, task IDs and screenshots are in `assets/TRIPO-EVIDENCE.md`.

**Pipeline.** Raw GLBs are 3–5 MB each (mostly textures). I wrote a small
optimizer that downscales textures to 512px JPEG inside the GLB while keeping
the meshopt-compressed geometry untouched — each model lands at ~300 KB.
Fifteen models, 4.6 MB total, lazy-loaded.

**Three.js integration.** The game keeps its Canvas core (it works everywhere,
even if WebGL fails) and gains a transparent Three.js overlay synced to the
game state: you pilot the Tripo airship between windmill islands, falling
parts and storm rocks are real 3D models, the assembly screen floats the
head/core/limb models around your robot (cards now show Tripo thumbnails),
and the boss fight is robot vs. golem in 3D with a lunge animation.
Verified headless: full run collect → assemble → battle → victory, no console
errors.

**Trailer.** Recorded the beats from the live build and cut a 41-second
trailer with burned-in captions (`trailer.mp4`).

**Next**

1. Sound polish and a second golem phase if time allows.
2. Submit in the January window (2027-01-01 to 01-31): game link + this
   devlog + trailer + Tripo usage evidence.

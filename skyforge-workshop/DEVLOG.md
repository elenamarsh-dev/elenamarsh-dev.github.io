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

# Old Pinnie Parlour — Pinball SFX Pack

![Pack cover](cover.jpg)

Labelled pinball sound effects for the cabinets on
**[The Old Pinnie Parlour](https://theoldpinnieparlour.grok.me/)**
plus a generic arcade library.

**68 WAVs.** Every file name says what the sound is. The human sentence is in `CATALOG.md`. Open `preview.html` to click-play with labels.

**Public repo:** https://github.com/MickMickMick73/Old-Pinnie-Parlour-Pinball-SFX-Pack  
**Created for:** MickMickMick73 via Grok (xAI)  
**Date:** 2026-08-24

---

## Machines

| Folder | Parlour cabinet | Colour of the sound |
|--------|-----------------|---------------------|
| `sfx/generic/` | Any table | Classic arcade coils, rubber, wood, bells |
| `sfx/old-pinnie/` | [The Old Pinnie](https://theoldpinnieparlour.grok.me/play/pinnie) | Brass rails, burgundy wood, Queensland pub EM |
| `sfx/front-glass/` | [Front Glass](https://theoldpinnieparlour.grok.me/play/front-glass) | Wine felt, gold rails, glassy showpiece |
| `sfx/grok-special/` | [Grok Special](https://theoldpinnieparlour.grok.me/play/grok-special) | Void felt, starlight, ASK lamps, a 42 |
| `sfx/judgment/` | [Judgment](https://theoldpinnieparlour.grok.me/play/judgment) | 1991 war-machine, skull, cannon, payback |
| `sfx/squish-mellow/` | [Squish Mellow](https://theoldpinnieparlour.grok.me/play/squish-mellow) | Pastel plush, frog / cat / chick, hug the lamps |

Other parlour titles (Crypt Runners, Rooftop Rush, Lunchbox Legends, Neon Raid) are **not pinball** and are not in this pack.

---

## What you get (types)

A variety of each gameplay type, not one lonely beep:

| Type | What it is | Generic variants | Themed |
|------|------------|------------------|--------|
| Flipper | Coil up / bat down | 3 | 5 (one per cabinet) |
| Bumper | Pop bumper hit | 3 | 5 |
| Slingshot | Side rubber kicker | 2 | Old Pinnie, Squish |
| Plunger | Shooter launch | 2 | Old Pinnie, Front Glass |
| Drain | Ball lost / outlane | 2 | 5 |
| Rollover | Lane / wire switch | 1 | Old Pinnie, lamps |
| Target | Standup + drop bank | 2 | — |
| Spinner | Gate whir | 1 | — |
| Ramp | Plastic / steel enter | 1 | Judgment steel |
| Saucer | Hole catch + kickout | 1 | Grok hub, Squish hug |
| Knocker | Extra-ball cabinet knock | 1 | Old Pinnie |
| Chime | Score bells | 1 | Old Pinnie, Front Glass |
| Tilt | Warning buzzer | 1 | — |
| Award | Extra ball, multiball, jackpot, ball save, skill shot | 4 generic | Grok / Judgment / Squish jackpots |
| UI | Coin credit, game over | 2 | — |
| Ball | Rolling loop | 1 | — |
| Unique | Glass tap, gold rail, void whoosh, cannon, magnet lock, red alert | — | Front Glass / Grok / Judgment |

Open **`preview.html`** in a browser (same folder as `sfx/`) to listen with labels on screen.

---

## Layout

```
sfx/generic/           generic-flipper-up-01.wav …
sfx/old-pinnie/
sfx/front-glass/
sfx/grok-special/
sfx/judgment/
sfx/squish-mellow/
catalog.json           machine-readable labels
CATALOG.md             human table
preview.html           click-to-play listener
jobs.json              Sonilo prompts (for rebuild)
AGENTS.md              wiring notes for Grok Build
LICENSE
```

WAV, mono-or-stereo as returned by the generator, typically 1–5 seconds (4 s loop for ball roll).

---

## License

See `LICENSE`.

- **generic / old-pinnie / front-glass / grok-special** — original MiX audio, credit requested.
- **judgment / squish-mellow** — original fan-style SFX, **non-commercial fan use**. Not official. No celebrity voices. Squishmallows is a trademark of its owner.

Generated with [Sonilo](https://sonilo.com) text-to-sfx. No API keys in this repo.

---

## Rebuild (owner machine only)

```powershell
python generate_pack.py
```

Needs a local Sonilo key. The script skips files that already exist and stops on HTTP 402.

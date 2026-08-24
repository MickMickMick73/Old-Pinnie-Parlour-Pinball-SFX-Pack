# Agent notes — Old Pinnie Parlour Pinball SFX Pack

Read this before regenerating or wiring the clips into a table.

## What this is

Labelled WAV one-shots (plus one ball-roll loop) for the five pinball cabinets on
[The Old Pinnie Parlour](https://theoldpinnieparlour.grok.me/) plus a generic arcade set.

| Folder | Machine on the parlour |
|--------|------------------------|
| `sfx/generic/` | Any table |
| `sfx/old-pinnie/` | The Old Pinnie |
| `sfx/front-glass/` | Front Glass |
| `sfx/grok-special/` | Grok Special |
| `sfx/judgment/` | Judgment |
| `sfx/squish-mellow/` | Squish Mellow |

**Do not regenerate the WAVs unless the owner asks.** Use the files.

## How to pick a clip

1. Open `CATALOG.md` or `catalog.json`.
2. Match `type` (flipper, bumper, drain, …) then `folder` (machine).
3. Filename = clip id = what it is. Example: `generic-flipper-up-01.wav`.

## Wiring (Web Audio / Three / Babylon)

```js
const buf = await (await fetch('sfx/old-pinnie/old-pinnie-flipper-01.wav')).arrayBuffer();
const audio = await ctx.decodeAudioData(buf);
```

Suggested map for a table:

| Event | Generic fallback | Themed example |
|-------|------------------|----------------|
| Flipper fire | `generic-flipper-up-01` | `{machine}-flipper-01` |
| Flipper rest | `generic-flipper-down-01` | (generic) |
| Pop bumper | `generic-bumper-hit-01` … `03` | `{machine}-bumper-01` |
| Slingshot | `generic-slingshot-01` | `{machine}-slingshot-01` if present |
| Plunger | `generic-plunger-launch-01` | `{machine}-plunger-01` |
| Drain | `generic-drain-01` | `{machine}-drain-01` |
| Jackpot | `generic-jackpot-01` | `{machine}-jackpot-01` if present |

Rotate bumper variants (`01`/`02`/`03`) so repeats do not sound cloned.

## Hard rules

- No celebrity voice clones.
- Judgment / Squish Mellow folders are **non-commercial fan use** (see LICENSE).
- Do not commit Sonilo API keys.
- Preview: open `preview.html` locally (needs the `sfx/` tree next to it).

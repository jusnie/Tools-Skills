# Every Country's Craziest Soldier · Part 1 — Philippines (Jose Calugas)

An animated 9:16 short built from `beat_sheet.md`, `narration_script.md`, `sources.md` and
`assets/storyboard_sheet_1.jpg`. **Narrator only — no music bed, no sound effects**, as requested.

**Deliverable:** [`out/calugas-part1.mp4`](out/calugas-part1.mp4) — 1080×1920, 30 fps, 48.7 s, H.264 + AAC.

## What is in here

| Path | What it is |
|---|---|
| `out/calugas-part1.mp4` | Final video with the narration track |
| `assets/storyboard_sheet_1.jpg` | The approved storyboard contact sheet (source of truth for frames) |
| `data/beats.json` | Beat definitions: captions, highlight words, plates, big numbers, stamps, camera moves |
| `data/timeline.json` | Final timings measured from the voice track + per-word caption timings |
| `data/beat_sheet.md` | Beat sheet re-timed to the actual narration |
| `data/narration_script.md`, `data/sources.md` | The original script and sourcing |
| `audio/voice/c1…c9.mp3` | Narration takes (two beats each) |
| `src/` | The animation renderer (canvas → frames → H.264) |
| `build/` | Scratch: stills, contact sheet, silent render, voice track (git-ignored) |

## How the animation is made

Two layers composited at **1080×1920 / 30 fps**:

1. **Painted environment plates** (`assets/plates/`) — flat-vector illustrated backgrounds in the
   reference style: sunset parade grounds, a shelled battery, a jungle camp at dusk, a memorial hill,
   a satellite view of Luzon. Each beat slowly pushes in or drifts across its plate (Ken Burns), and the
   plates are pre-processed (lanczos upscale + light blur + grain) so they stay clean at full frame.
2. **Animated characters and effects drawn in code** — the slim illustrated soldier rig below, plus
   smoke, embers, muzzle flashes, shell bursts, dust and vibration.

The character rig is drawn live:

- **Layered staging** — sky gradient → sun with rotating god rays → two mountain ridges → palm and
  tent silhouettes → ground plane → figures → foreground grass. Each layer has its own depth cue.
- **Characters** are parametric: head, helmet, torso, arms, legs and props are posed per frame, so they
  salute, march, run, cook, aim and dig. Each carries a rim light on the sun side, a cast shadow and a
  slung rifle that swings with the pose. Proportions, outlines and shading follow the reference frames.
- **Ambient motion in every beat** — drifting dust motes, smoke plumes, fire flicker and embers, muzzle
  flashes, shell bursts, dirt fountains, expanding sound rings, drifting light shafts, moonlit fireflies.
- **Camera** — slow push-ins (1.00 → 1.05), a pan on the retreat and the escape, a globe-to-pin zoom on
  the Bataan map, a whip on "Some turned back", and a shake on the shelling and gun beats.
- **Cuts** — a 4-5 frame white flash on every cut, baked into the scene so the whole film is one encode.
- **Type system** — Anton for captions, Oswald for plates and labels. Word-by-word captions, white with a
  heavy black stroke, the punch word in gold `#F2B01E`. Location plates type in letter by letter.
  Big numbers scale-pop, stamps slam in with a shake.
- **Grade** — warm/cool split-tone (`soft-light`), vignette, fine dither grain (also kills gradient banding),
  and a bottom scrim so figures never collide with the frame edge.

## Rebuild

```bash
npm install                     # @napi-rs/canvas, fontsource fonts
export FFMPEG=/path/to/ffmpeg   # ffmpeg 6+ with libx264

node src/render.mjs still 4,9,16        # preview single frames -> build/stills (PNG)
node src/render.mjs sheet               # contact sheet -> build/sheet/sheet_preview.png
node src/audio.mjs split                # split takes on pauses, build data/timeline.json
node src/audio.mjs track                # mix narration -> build/voice_track.wav
node src/video.mjs --crf=20             # render frames -> build/video_silent.mp4

ffmpeg -i build/video_silent.mp4 -i build/voice_track.wav \
  -c:v copy -c:a aac -b:a 192k -af apad -t 48.67 \
  -movflags +faststart out/calugas-part1.mp4
```

Rendering is about 90 ms per frame (≈2.2 minutes for the full 1,456 frames on 2 cores).

## Reference match

The second pass was rebuilt against the reference video (`ref`, "Every Country's Craziest Soldier"
Part 7) and now matches its language:

- illustrated environments instead of flat gradients
- characters at roughly a fifth of frame height, standing in the plate's own ground plane
- the same type stack: bold outlined captions, gold punch words, dark location plate with a gold rule,
  scale-popped numbers, slanted stamps, rotated paper notes
- soft god rays, embers and dust over every scene

## Notes on fidelity to the storyboard

- Every beat, caption, plate, big number and stamp comes from `beat_sheet.md`, so the story order and the
  on-screen words are identical to the approved sheet.
- The sheet's cell 4 (Scouts) showed a flag with no pole; the video puts it on a pole at the parade ground edge.
- Beat 8 was storyboarded as a face close-up. On screen it is now a wide of the silenced gun position with
  one figure listening, which reads better in motion than a cropped face.
- Maps are stylized drawings, not survey-accurate — same caveat as `sources.md`.

## Sources

See `data/sources.md`. Key facts (age 23, mess sergeant in Battery B, ~16 volunteers, half a mile, ~2 p.m.
on 16 Jan 1942 near Culis, Medal of Honor 30 Apr 1945 at Camp Olivas, only Filipino recipient until 2000)
are from U.S. Army / DOD News and the National WWII Museum.

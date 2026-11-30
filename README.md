# Animation

Code-driven short-form story videos. Each project folder contains the research, beat sheet,
storyboard, animation source and the rendered video.

## Projects

### [calugas-part-1](calugas-part-1/) — Every Country's Craziest Soldier, Part 1: Philippines

A 48-second 9:16 animated short about Sgt. Jose Calugas, the Philippine Scouts mess sergeant who
manned a howitzer under shellfire at Bataan and was the only Filipino recipient of the Medal of Honor
for fifty years.

- **Video:** [`calugas-part-1/out/calugas-part1.mp4`](calugas-part-1/out/calugas-part1.mp4) — 1080×1920, 30 fps, H.264 + AAC
- **Audio:** narrator only, no music, no sound effects
- **Built from:** `beat_sheet.md`, `narration_script.md`, `sources.md` and the approved
  `storyboard_sheet_1.jpg`
- **How:** every frame is drawn and animated in code (canvas → raw frames → ffmpeg), not zoomed stills

See the project README for the pipeline, timings and rebuild commands.

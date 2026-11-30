---
name: story-shorts
description: Produce 9:16 short-form story videos (TikTok, YouTube Shorts, Instagram Reels) with an ask-first, storyboard-sheet-second, video-last workflow. Covers intake questions, research and script, beat sheet, style bible and key frames, a storyboard contact sheet for approval, voiceover and word-by-word captions, scene animation, and final assembly with ffmpeg. Use this skill whenever the user wants a short video, Short, Reel or TikTok, a "Craziest ___" or country/era/theme series, a history, war-hero, crime, mystery or science explainer, a cartoon or flat-vector animated story, a storyboard, or a beat sheet, even if they don't say "skill" or name the format. Works for any topic, visual style or language.
---

# Story Shorts: Ask First, Storyboard Sheet Second, Video Last

Reference format: "Every Country's Craziest Soldier" (Part 7, Canada). About 60s, 9:16, 30 fps, 14-18 beats of about 4s, flat-vector animation, big gold-keyword captions, a hook stat, and a "Which country next?" call to action.

A second reference is a simple cartoon explainer (Filipino casino story): round-head stick characters, flat colored rooms, one caption line per frame, each frame tagged with a timestamp and a one-word label such as "14.7s pasok".

The workflow works for any topic, style or language, not just war history.

## The rule

NEVER render video before frames are approved. Order is fixed:

1. Intake
2. Research and script
3. Beat sheet
4. Style bible, frame prompts and key frames (one still per beat)
5. Storyboard contact sheet(s): many frames in one image
6. Review the sheet, fix bad frames, get approval
7. Voiceover and timing
8. Animate stills into one clip per scene
9. Concat, add audio, final check

One full render per request. Fix single scenes, not the whole video.

## Step 0: Intake (ALWAYS first, before any research or drawing)

Ask with the question tool available in the session (AskUserQuestion, or `ask_user_input_v0` with tappable options). Max 4 questions per card; use two cards if needed. If the person already answered something, skip it. If unattended, pick the defaults, state them at the top, and carry on.

**Card 1**
1. **Topic / niche**: War heroes and soldiers | Strange-but-true history | Crime and mysteries | Science and inventions | Other (typed)
2. **Series format**: One-off video | Series by country | Series by era | Series by theme (e.g. "Craziest ___")
3. **Country / region / era**: free text if the series is by country or era. Offer: Philippines, USA, Japan, UK. User can type any.
4. **Length**: 30s | 45s | 60s (default) | 90s

**Card 2**
1. **Visual style**: Flat vector with sunset gradients (reference) | Simple cartoon stick-figure explainer (reference) | Dark comic / graphic novel | Retro paper-cut / vintage map | Minimal motion graphics with maps | Other
2. **Narration language and voice**: English documentary male | English female | Filipino/Tagalog | Other; or captions-only with music
3. **Platform**: TikTok | YouTube Shorts | Instagram Reels | All (default: all, keep 9:16, safe zones for all)
4. **Tone**: Epic and serious | Light and witty (reference) | Dark and suspenseful

Optional follow-ups only if useful: specific person or event to cover (or "you pick"), series name and part number, channel name or handle for the end card, brand colors, and content-sensitivity limits (graphic violence, living persons).

Save the answers as `brief.json` in the working directory and reuse them for every later step. Show the brief back in one short block.

## Quality bar (match or beat the reference)

Measured from the Part 7 reference (63s, 30 fps, about 1 Mbps at 576x1024). We render 1080x1920 at CRF 18, so output should look sharper.

### Visuals
- Every frame has 5 depth layers: gradient sky with textured clouds, far silhouettes (trees, church, windmill), midground, characters, foreground grass or debris. Nothing is a flat single plane.
- Constant ambient motion, even while characters are still: god rays rotating slowly, floating dust particles, drifting clouds, a spinning windmill, a pulsing sun with lens flare, flickering fire and muzzle flashes.
- Characters are drawn from reusable parts (head, hat, torso, arms, legs) so they can be posed and animated, not just slid across the frame. Props change the story: a blindfold becomes sunglasses, a sign slides in, a stamp slams down.
- Crowds are built by repeating one sprite in perspective with slight pose and tint differences (the "93 captured" row of soldiers).
- Map beats use real satellite imagery, a slow globe-to-region zoom, a white outline of the country, and a red pin with a label. Use public-domain imagery (NASA) or draw it; do not copy a copyrighted map.
- Color script is deliberate: each beat has a mood color and the light source stays consistent inside a beat.
- Intro and end card are fixed templates; every other beat is unique. No two consecutive beats share the same composition.

### Motion and editing
- Cuts are masked: a quick white flash (about 4-6 frames) or a whip between beats, never a bare jump on a still. Impact beats add a camera shake and a speed-line or flare burst.
- Each beat opens with a push-in (1.00 to 1.06) and settles; scale pops (110% to 100%) land the big number or word.
- Big-number and headline punch text: very large gold type with a thick black outline, scale-pop in with a short overshoot, then a small white caption under it.
- Location/date plate: dark plate with a gold left bar, text typed in letter by letter, hold, then fade out. Line 1 is the place, line 2 the date or context in smaller gold type.
- Stamps ("REFUSED", "HOME TO CANADA" orders) slam in rotated with a tiny shake and a thud sound.

### Captions
- Words appear one at a time in sync with the voice, centered at about 40% from the top, 1-6 words on screen, white with a heavy black outline.
- The key word turns gold on the beat it is spoken. The line clears at each new thought.
- Captions never sit on the top 12% or bottom 20%.

### Audio
- Voice is dry, close, and fast with no long silences. A tense cinematic bed runs under everything. Hits on number and reveal beats, whooshes on cuts and the globe zoom, a thud on stamps.
- Loudness: the reference measures about -9.7 LUFS integrated with very flat dynamics (LRA about 2 LU). Aim for -11 to -9 LUFS integrated and a true peak at or below -1 dB, with the music ducked 8-10 dB under the voice.
- Check with: `ffmpeg -i out.mp4 -af ebur128=peak=true -f null -`

### Pacing
- About 16 beats in 63 seconds (one per 3.5-4 s). The hook lands in the first 2 seconds.
- Every beat adds new information; no filler beats.
- End with a clear call to action and a visible next-part teaser.

**Before sending the final video, score it against this list and fix any miss.** If a frame fails the 5-layer or ambient-motion test, redo that scene only.

## 2. Research and script

- Choose the subject from the brief. If the person said "you pick", search the web for 3-5 candidates for that country/topic and offer them in a card with the hook stat for each, then proceed with their pick.
- Search the web for dates, places, numbers, names. Never invent stats. Note sources.
- Pick the hook stat first (e.g. "93 captured by one man"). The story builds toward it.
- Word budget: about 2.4 words per second of target length (60s = 130-160 words). Lines of 3-8 words, one idea each.
- Structure, scaled to length:
  - **HOOK** (first 6%): series title + shocking claim
  - **WHO/WHERE** (to 20%): place (map beat), age or era, setup
  - **ESCALATION** (to 75%): 3-4 escalating moments, each with a place/date tag and one big number or word
  - **PAYOFF** (to 92%): legacy, consequence, proof it was real
  - **CTA** (last 8%): "Which {country/topic} next? Comment below. Follow for Part N"
- Tone follows the brief. Treat real people and victims with respect. Avoid graphic gore; no hateful content.

## 3. Beat sheet (table)

Per beat: number, start time, duration, narration line (the exact caption text), one-word label (e.g. "pasok", "chips", "cherry"), highlighted word, location/date tag, scene description, camera move, SFX, mood color.

Keep each caption to one short line that fits on two lines of the frame. A new visual every 3-4 seconds. Never hold a frame longer than 5s.

## 4. Style bible and key frames

Write the style bible from the chosen style and paste it verbatim into every frame prompt so the series stays consistent.

**Default flat-vector style:**
- Flat 2D vector, soft gradients, chunky rounded characters, minimal faces, one identifiable hero trait (eyepatch, bandage, hat)
- Dramatic sky gradients, lens flare, god rays, vignette
- Layered parallax: sky / far silhouettes / midground / foreground characters / ground detail
- Mood palette: warm orange = action, red = defiance, navy = night, bright blue/teal = legacy payoff, near-black = hook and CTA
- Fixed template frames: hook (flag or symbol with glowing silhouette), map beat (globe zoom to the place, pin, label), closing card ("WHICH ___ NEXT?")

**For another style**, define the equivalent: palette, line style, character design, background layers, lighting, and what stays constant across parts.

### Text system (draw text in code, not in the image generator)
- Heavy condensed sans (Anton / Bebas Neue), white, gold (#F5C518) on the key word, black stroke and shadow. Make font, accent color and plate style configurable from the brief.
- Location tag: top-left dark plate with accent bar, line 1 place, line 2 date/context
- Big-number beats: huge accent number + small caption
- Stamp overlays (e.g. "REFUSED") in red, rotated
- Safe zone: keep text out of the top 12% and bottom 20%
- Non-English narration: use a font with the needed glyphs; check it renders.

### Generating stills
Generate stills at 1080x1920 with available image generation, or draw with code (SVG/HTML/PIL). Keep backgrounds and characters separate from text. Save `frames/NN_name.png` (clean) and `frames/NN_name_text.png` (with text).

## 5. Storyboard contact sheet (the approval artifact)

Before any video, put ALL key frames into contact sheet images so the whole story reads at once, like a printed storyboard.

**Layout**
- 6 columns x 5 rows = 30 frames per sheet (5 columns if captions are long). More than 30 beats: Sheet 2, Sheet 3, and so on, in reading order, left to right, top to bottom.
- Each cell is one frame cropped to 9:16, tightly packed with a thin gutter.
- Burn the narration caption at the bottom of each cell: white bold, black outline, the same text that will appear in the video.
- Burn a tag at the top-left of each cell on a dark strip: `start-time label`, e.g. `14.7s pasok`, `26.2s chips`, `47.4s cherry`.
- Put the beat number in a corner of each cell so changes can be requested by number or label.
- Give the hook beat and the payoff beat an accent border.

**Build**
Build the sheet from the saved stills with PIL or ffmpeg (`xstack` or `tile`), never by asking an image generator for the whole sheet, so every frame stays consistent and can be redone alone.

**Output**
`storyboard_sheet_1.jpg` (about 2160 px wide so captions are readable) and `storyboard.json` mapping each cell to beat number, time, label, caption and frame file.

## 5b. Review before animating

- Look at every sheet yourself first. Check: the story reads in order, no caption typos, character and room consistency, nothing under the safe zones, even pacing, hook beat visually strongest. Open the 3 busiest frames at full size.
- Send the sheet(s) to the user and ask for notes by beat number or label ("change #12 chips"). Regenerate only those frames and rebuild the sheet. Wait for approval when the person is present. If unattended, fix issues yourself and say what changed.
- If the voiceover changes timings, update the timestamps and rebuild the sheet.

## 6. Voiceover and timing

- Voice per the brief (TTS or provided). Documentary pacing, slightly fast.
- Measure each line's length and set beat durations to line length + 0.2s. Update the beat sheet.
- Captions: word-by-word, timed to the voice (use per-word timestamps), 1-6 words on screen, white with a heavy black outline, key word turns gold when spoken, line clears at each new thought. Render them as an overlay pass so voice changes only redo the captions.

## 7. Animate scenes

- One mp4 per beat, identical size, fps, and encoder settings. Write to a temp name ending `.mp4`, rename after ffmpeg exits 0.
- Motion for stills: slow push-in (1.0 to 1.08), parallax drift, light-ray rotation, flicker on fire and flashes, characters sliding in 40-80px.
- Held still base:
  ```
  -framerate 30 -i s.png -vf format=yuv420p,loop=-1:1,trim=duration=D -c:v libx264 -crf 18 -preset veryfast -pix_fmt yuv420p
  ```
- Cuts follow the quality bar: a 4-6 frame white flash or whip on each cut, a shake plus flare burst on impact beats, a scale pop on number beats. Bake each flash or crossfade inside the scene file so the concat stays `-c copy`.
- Add ambient motion layers to every scene (rotating rays, drifting dust, clouds, spinning props) as separate overlays so it is cheap to re-render one scene.

## 8. Assemble

- Concat demuxer with `-c copy`, then add audio with `-c:v copy -map 0:v -map 1:a`.
- Mix: voice on top, music bed under it ducked 8-10 dB, impact hit on each number beat, whoosh on map zoom. Music matches the tone in the brief.
- Final check: extract frames at 0s, middle, and the last 2s and look at them. Confirm duration, 9:16, audio present.

## Series rules

- Number every part. End each with the next-topic CTA. Keep intro, map beat, and closing card identical across parts.
- Keep a ledger (`series.json`): topic, country, subject, hook stat, part number, date, sources.
- Suggest a title and caption with a pinned-comment prompt that asks for the next country or topic.

## Delivery

Send the final mp4, the storyboard sheet(s), the beat sheet, and the sources list. One line on the next part idea.

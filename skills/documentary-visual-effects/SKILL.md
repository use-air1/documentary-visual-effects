---
name: documentary-visual-effects
description: Select, customize, and locally render documentary visual effects, including emotional micro-effects, evidence reveals, explicit coordinate tracks, supplied map paths, masks and documentary source comparisons, smooth camera movement, real alpha-layer parallax, match cuts, rare exclusion blends, color and texture treatments, comparison layouts and retiming. Use on history, sports, educational, and evidence-driven documentary edits. No text animation or footage acquisition.
---
# Documentary visual effects
Use the documentary edit's narration, authentic supplied footage, and explicit editorial purpose first. Read `engine/EDITORIAL.md` for emotionally motivated selection and `engine/CATALOG.md` for executable IDs. Choose by intent, not novelty. Do not add an effect to every cut. Ordinary wipes, iris, generic dissolves, film-strip and generic zoom transitions are deliberately removed. Exclusion and a light-leak hard cut remain specialty options, never defaults. Start with hard cuts and gentle reframing, use transitions only for real changes in time, place, context, or emphasis.

- Smooth camera shake uses continuous low-frequency curves, not random frame jumps. Restrained zoom is normally around 1.03–1.12 over 3–6 seconds. Preserve important faces, scores, geography, and source identifiers.
- True layered parallax requires a full-frame opaque backing and two or more aligned separately cut-out transparent PNGs, ordered back to front. Do not pretend a flat image has recovered 3D depth. Rack focus operates across those separate layers.
- Exclusion transition is mathematically distinct from difference: per-channel exclusion is A+B-2AB, mixed into a normal crossfade with a smooth envelope that is zero at both endpoints. Use rarely; strength 0.25–0.55.
- Prefer a deadpan punch, delayed reveal, real freeze detail, visual callback, or negative-space expansion when the beat warrants it. Do not manipulate real reactions to create a joke; use sourced evidence, or explicitly labeled original illustrations. Semantic recipes are editorial choices, not automatic understanding.
- Match cuts are cut decisions, not filters: verify a shared shape, action phase, or dominant color in actual outgoing/incoming frames. The render presets cut at the midpoint; you must trim or align source clips. No arbitrary match cut.
- Color, grain, focus and light leaks should serve the intended visual evidence. Never age footage to make it look genuinely archival, change evidence colors, or hide chronology. No gratuitous moving shadows.

Read `engine/PRACTICAL.md` for the 25 evidence-directed visual additions. Require verified paths and tracks supplied by the user or explicitly derived from source data, never infer geography or tracking. Masks must align to rendered canvas. Pixelation/blur are not guaranteed anonymization. For actual privacy protection use opaque cover.

## Run
Copy the full `engine` folder to a writable project directory. Python 3.10+ and FFmpeg / FFprobe must be installed. Run `python -m pip install -r requirements.txt` once. Then:
```
python render.py list
python render.py info handheld-drift
python render.py render slow-push --from photo.jpg --duration 4 --intensity .5 --anchor .56 .5 --output push.mp4
python render.py render deadpan-punch --from sourced-photo.jpg --duration 2 --anchor .54 .43 --output punch.mp4
python render.py render ink-highlight --from verified-document.png --duration 2 --region .20 .42 .55 .07 --output ink.mp4
python render.py render evidence-loupe --from photo.jpg --anchor .40 .60 --duration 3 --output evidence.mp4
python render.py render parallax-track --layer background.png --layer middle.png --layer foreground.png --duration 4 --output parallax.mp4
```
All effects are rendered from actual media when supplied, not from baked demo screenshots. Effects without supplied media show original illustrative art for a technical smoke test. The engine renders silent MP4; source audio stays on its own edit track. It normalizes media to selected aspect ratio by centered cover-crop (archival matte and side-by-side-fit preserve whole views), uses frame sampling for retime (not optical flow); pretrim source handles in the production timeline. Separate raw files remain untouched. Read `engine/README.md` for parameter limits and sample code.

Inspect first, middle and last frames and watch the motion. Check exact technical render parameters and evidence/rights before production. No Windows host activation, NLE import or unattended artistic judgment is implied. 

## Frame reliability
Version 1.3 retains the 92 curated techniques and audits the actual renderer across both aspect ratios. Use short media handles, preserve original audio on its own track, and insist on source-aligned masks/layers. Use `--inset .05 .50` with evidence-loupe to position the inset away from source labels. For batch quality control, run `python test_frames.py --report frame-qa.json --workers 3`; this verifies mechanical rendering and decoded frame counts, not a universal artistic guarantee. For production, inspect the actual subject/crop/overlay at output resolution, and render a short proof before committing.

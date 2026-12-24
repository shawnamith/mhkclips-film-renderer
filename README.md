# MHKCLIPS Film Renderer

Cloud-based FFmpeg assembly of Gemini/Veo clips into an eight-minute YouTube film. Works from an iPhone using GitHub Actions.

## Getting started
1. Generate clips in Gemini/Veo and narration separately.
2. Upload each asset to a storage service offering direct HTTPS downloads (not a preview/share page).
3. Edit `manifest.json` with your actual asset URLs. All 60 clips must be provided for full mode.
4. In **Actions → Render MHKCLIPS Film → Run workflow**, select **preview=true** for the first three shots, or false for all 60.
5. Download the artifact containing the MP4 and `qc.json`.

### Output
1920×1080, 30 fps, H.264 video and AAC audio. Optional music is mixed quietly under narration. The workflow checks video streams, narration loudness, shot count and approximate full-film duration.

### Important
The example manifest contains placeholders and will fail until replaced. No Gemini/Veo generation is included. GitHub Actions minutes, Veo access and asset hosting may have costs or quotas. The first preview uses the beginning of the narration, and the full render expects ~480 seconds of video and matching narration. Keep narration and third-party media licensed for commercial use.

### Files
- `.github/workflows/render-film.yml` — manual cloud rendering workflow
- `scripts/render.py` — download, validate, normalize, assemble, mix and QC
- `manifest.json` — 60-shot sample manifest

This repository is independent of Auto-Documentary.

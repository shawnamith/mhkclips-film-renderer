# MHKCLIPS — iPhone-only free-first film pipeline

Two independent workflows are available:

## 1. Auto-create MHKCLIPS Film (Free First) — new
**Actions → Auto-create MHKCLIPS Film (Free First) → Run workflow**

- Enter a title. Select **preview=true** first (24 seconds, three shots).
- After reviewing the preview, run again with **preview=false** for 60 shots / 480 seconds.
- Open the workflow run, then download the `mhkclips-auto-film-...` artifact.
- Artifact contains an MP4 with narration, `script.txt`, `storyboard.json`, `shot_prompts.txt`, `narration.wav`, and `qc.json`.
- No API key, Gemini subscription, paid video API, computer, or local Blender needed.
- Uses free/open-source tools on GitHub's hosted runner: Python, Pillow, espeak-ng, FFmpeg.

**Quality and creative limitation:** This is an original *illustrated 2D motion-graphics prototype*, with slow camera pushes and synthetic offline narration. It is **not 3D**, **not Veo**, and not equivalent to cinematic AI-generated footage. The storyboard is an authored 60-shot story template specifically for **What If You Were Trapped 1,000 Years in the Past?**. Changing the topic input changes the title/metadata, **not the underlying plot**. For genuinely arbitrary topic-to-script generation, a generative model or new authored template is required; no paid API is configured here.

### What the automated run does
1. Validates the fixed story structure with unit tests.
2. Produces 3 or 60 scene narration paragraphs, storyboard entries and shot prompts.
3. Draws original illustrated backgrounds and a consistent simplified Ethan character.
4. Adds gentle animated camera movement to each 8-second scene.
5. Generates an English offline narration using espeak-ng and fits it to each scene.
6. Joins the scenes into an MP4, adds AAC narration, validates streams and duration, and uploads outputs.

**Narration caveat:** Offline espeak-ng is robotic compared with premium neural voices; paragraphs longer than eight seconds are sped up. This pipeline is a working low-cost foundation, not a finished monetization-ready film. Review and substantially improve visuals, pacing, voice, storytelling and audio before publishing. GitHub Actions usage may count toward your plan's limits; artifacts expire after seven days.

## 2. Render MHKCLIPS Film — existing external-clips workflow
Use this separately after generating 60 clips with Veo or another source. Edit `manifest.json` to replace placeholder URLs, provide narration and optionally music, then select **Actions → Render MHKCLIPS Film**. It produces a 1080p 30 fps H.264/AAC MP4. Its assets must be hosted at direct HTTPS URLs.

The old renderer is preserved unchanged, and your **Auto-Documentary** repository is untouched.

## iPhone-only steps
1. Open [this repository's Actions page](https://github.com/shawnamith/mhkclips-film-renderer/actions) in Safari or the GitHub app.
2. Select **Auto-create MHKCLIPS Film (Free First)**.
3. Tap **Run workflow**, keep the default topic and `preview=true`.
4. When the run finishes, open its summary and download the artifact.
5. Review the preview; run with `preview=false` only when ready for the full eight-minute render.

### File map
- `.github/workflows/auto-film.yml` — new offline pipeline
- `scripts/story.py` — 60-shot original story and storyboard
- `scripts/offline_film.py` — motion graphics, narration and MP4
- `tests/test_story.py` — structural tests
- `.github/workflows/render-film.yml` — original external-clip assembly
- `scripts/render.py` — original external-clip renderer
- `manifest.json` — external asset placeholders

### Troubleshooting
If the workflow does not appear, ensure GitHub Actions is enabled and files are on the default branch. If a render fails, open the failed step logs and share the error. A successful commit is **not** proof of a successful cloud render; run the preview first.

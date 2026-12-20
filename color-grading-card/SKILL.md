---
name: color-grading-card
description: >-
  Turn a color grading or photo/video editing tutorial URL (Bilibili, YouTube,
  or any yt-dlp-supported site — Lightroom, ACR, Photoshop, DaVinci Resolve,
  etc.) into a high-resolution 1080px mobile vertical darkroom study card PNG
  combining clean 1080p before/after screenshots with vector-redrawn histograms,
  parameter sliders, and color palettes. Use whenever the user provides a color
  grading or retouching video link and asks to turn it into a study card,
  recipe card, cheatsheet, or visual summary card (e.g. "把这期调色视频做成学习卡片").
---

# Color Grading Card Skill

Transform any video tutorial URL into a crisp, publication-grade **1080px-wide (2x retina `2160px`) mobile vertical study card PNG**.

## Default Design Specification

Unless the user specifies different preferences (or asks to clarify design options first), use these proven defaults:

- **Deliverable**: High-resolution static PNG (`1080px` CSS width, `2x` scale -> `2160px` wide, auto-fit height).
- **Content Depth**: **Dual-track (思路 + 精确参数/步骤)** — combine underlying principles (why it works), exact step-by-step parameters/values, prerequisites, multi-scene adaptation, and troubleshooting/pitfalls.
- **Visual Strategy**: **Hybrid (图文结合)** — use clean, cursor-free 1080p screenshots from the video for Before/After and case examples; redraw all parameter sliders, histograms, curves, color swatches, and diagrams in crisp HTML/SVG.
- **Visual Theme**: **Darkroom / Pro Studio Dark Aesthetic** (`#0f1014` charcoal canvas, `#171920` elevated cards, subtle radial ambient glow matching the video's palette, warm gold `#e2b887` accents, tabular monospace numbers). See [design-system.md](./references/design-system.md) for reusable CSS tokens and SVG components.

## Step-by-Step Workflow

> Below, `<SKILL_DIR>` refers to the directory containing this `SKILL.md` file.

### 1. Create a Working Directory & Fetch the Video

Create a clean working directory inside the current workspace (or a temporary/project directory such as `./<slug>-study-card` if no workspace is active).

Run [fetch_video.py](./scripts/fetch_video.py) to fetch verified metadata, a lightweight A/V MP4 (for multimodal video/audio inspection), and a 1080p video stream (for crisp screenshots):

```bash
uv run --with yt-dlp python3 <SKILL_DIR>/scripts/fetch_video.py "<VIDEO_URL>" "<OUTPUT_DIR>/assets"
```

> **Important**: Never rely solely on web search for Bilibili `BV...` video titles or contents — BV IDs are case-sensitive and search results frequently mismatch. Always inspect the fetched metadata and video directly.

### 2. Watch & Extract Full Narration and Visual Timeline

Inspect `<OUTPUT_DIR>/assets/video_av.mp4` directly with your agent's multimodal file-reading capability (or transcribe/sample it with local tools such as Whisper plus frame extraction if your environment does not support native video input) to watch and listen to the full tutorial. Note down:
- Core thesis, style/method principles, and prerequisites.
- Exact timestamps of key software panels, parameter values, before/after views, and showcase examples.
- All caveats, conditional adjustments, and common pitfalls mentioned by the creator.

### 3. Extract 1080p Key Frames & Verify Exact Parameters

Use [extract_frames.py](./scripts/extract_frames.py) on `video_1080p.mp4` (falling back to `video_av.mp4` if 1080p is unavailable) to extract frames at the key timestamps you noted:

```bash
uv run --with opencv-python-headless python3 <SKILL_DIR>/scripts/extract_frames.py \
  "<OUTPUT_DIR>/assets/video_1080p.mp4" \
  "<OUTPUT_DIR>/assets/frames" \
  --times 17.5,58,135,171,207,236,354
```

- **Parameter Verification**: Crop software parameter panels (e.g., Lightroom/ACR/PS/DaVinci panels) if text is small, and inspect every panel crop visually with your image-reading tool to verify every single numeric value down to the exact digit.
- **Clean Photo Crops**: Crop Before/After and case-example images cleanly (removing software UI frames, watermarks, subtitles, and choosing frames where the mouse cursor is NOT over the photo). Inspect every cropped photo visually before embedding.

### 4. Build the 1080px Study Card HTML

Read [design-system.md](./references/design-system.md) for the CSS design tokens, slider tracks, histogram/diagram SVG patterns, and 4-section card architecture.

Write `<OUTPUT_DIR>/study_card.html` with:
- **Header**: Top film-strip metadata bar (preserve exact case of `BV...` / video IDs — never apply `text-transform: uppercase` to case-sensitive IDs!), gradient title, creator credit, and a 5-swatch color palette sampled from the tutorial's visual result (if applicable).
- **Section 01**: Visual Before/After comparison (or Hero Output Showcase) + Vector Diagram of the core principle (e.g., Histogram compression, workflow architecture, or lighting setup).
- **Section 02**: Prerequisites / Preparation checklist (3-column cards).
- **Section 03**: Step-by-step exact parameters / actions with vector-redrawn sliders, exact tabular monospace values, and concise 1-line "why" annotations.
- **Section 04**: Multi-scene adaptation gallery + 3-column troubleshooting / pitfalls callouts.
- **Footer**: Source attribution (Creator, Video Title, Platform & ID).

### 5. Render to 2x High-Res PNG & Mandatory Visual QC

Run [render_card.py](./scripts/render_card.py) to render `<OUTPUT_DIR>/study_card.html` into a crisp `2160px`-wide full-page PNG using headless Google Chrome CDP, and automatically slice it into 3 vertical QC previews:

```bash
uv run --with websocket-client --with opencv-python-headless python3 <SKILL_DIR>/scripts/render_card.py \
  "<OUTPUT_DIR>/study_card.html" \
  "<OUTPUT_DIR>/<slug>_study_card.png" \
  --qc-dir "<OUTPUT_DIR>/qc"
```

**Mandatory Visual QC**:
1. Visually inspect all generated QC slices (`qc/part_1.jpg`, `qc/part_2.jpg`, `qc/part_3.jpg`) using your image-reading tool.
2. Verify:
   - Zero clipped text, overlapping elements, or broken images.
   - All numeric values match the 1080p video frames 100%.
   - Video IDs (like Bilibili `BV...`) preserve exact letter casing.
   - Photos are clean (no stray cursors, UI edges, or subtitle bars).
3. If any flaw is found, fix `study_card.html`, re-run `render_card.py`, and verify again.

### 6. Deliver the Final Card

Present the output path (or a clickable `file://` link, if supported) to the final PNG along with a concise summary of the extracted parameters/insights.

# Darkroom / Studio Study Card Design System (1080px Mobile Long Image)

## 1. Core CSS Tokens

```css
:root {
  --bg-canvas: #0f1014;
  --bg-card: #171920;
  --bg-card-2: #1d2029;
  --bg-track: #262a35;
  --border-subtle: rgba(255, 255, 255, 0.08);
  --text-primary: #f2f1ee;
  --text-secondary: #a8abb8;
  --text-muted: #707485;
  /* Adapt these 3 theme accents to echo the video's visual mood */
  --accent-gold: #e2b887;
  --accent-rose: #d9a1b1;
  --accent-blue: #8ca8dc;
  --accent-warn: #e5a96d;
}
```

- **Canvas**: `width: 1080px; padding: 44px 48px 52px;` with subtle radial ambient gradients matching the tutorial's palette.
- **Fonts**:
  - Body: `"PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", -apple-system, BlinkMacSystemFont, sans-serif`
  - Numeric/Meta (`.mono`): `"SF Mono", "Menlo", "Monaco", "Consolas", monospace; font-variant-numeric: tabular-nums;`
- **Case Sensitivity**: Never apply `text-transform: uppercase` to Bilibili `BV...` or YouTube video IDs.

## 2. Standard 4-Section Card Architecture

1. **Top Meta Bar + Hero Header**
   - Meta bar: `DARKROOM STUDY CARD · NO.XX` | Pill badge (`LIGHTROOM / ACR 调色速查` or topic badge) | `BILIBILI · BV...`
   - Gradient H1 (`46px`), concise 1-line subtitle (`18px`) crediting the creator and core takeaway.
   - 5-swatch Palette Strip (optional, ideal for color grading / design / photography tutorials).
2. **Section 01 · Visual Comparison & Core Principle**
   - 2-column Before/After photo grid (`aspect-ratio` matching source photos, crisp corner badges + dark bottom gradient caption).
   - Embedded Vector SVG Diagram illustrating the underlying logic (e.g., Before/After Histogram, Tone Curve, Pipeline Flow).
3. **Section 02 · Prerequisites / Preparation (3-Column Cards)**
   - 3 compact cards with thin `3px` top gradient accent bars covering shooting/input conditions that make the method work.
4. **Section 03 · Step-by-Step Exact Parameters (Vector Sliders)**
   - One `.step-card` per software panel / stage.
   - Each parameter uses a `.slider-item` with:
     - Label + group tag on left, bold `.mono` value (`-100`, `+65`) on right (blue for negative, warm gold/rose for positive).
     - `8px` rounded track with center `0` tick, colored fill bar from `50%` to thumb position, and `14px` white thumb dot.
     - Concise 1-line "why" annotation (`12.5px`) directly beneath the track.
5. **Section 04 · Multi-Scene Adaptation & Troubleshooting**
   - 3-column 4:5 gallery strip showing the recipe applied across different scenes.
   - 3-column `.tip-box` troubleshooting grid (`⚠` warning accent) explaining how to adapt when the result is off.
6. **Footer**
   - Creator & tutorial title attribution on left, `1080PX STUDY CARD · MADE FOR MOBILE REVIEW` on right.

## 3. Slider Position Math (`-100` to `+100`)

For a slider value `v` in `[-100, +100]`:
- Thumb position: `left = 50 + (v / 2)%` (clamp extreme `-100` to `2%` and `+100` to `98%` so the thumb stays inside the track).
- Fill bar:
  - If `v < 0`: `left = 50 + (v / 2)%`, `width = abs(v) / 2%`
  - If `v > 0`: `left = 50%`, `width = v / 2%`

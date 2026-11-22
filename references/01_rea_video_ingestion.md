# Module 01: `rea-video` Decomposition Ingestion

When reverse-engineering a reference viral Short (or benchmarking a competitor), consume the deterministic artifact directory produced by `rea-video decompose`. Do not guess shot lengths, subtitle density, or audio balance from memory—extract them directly from the JSON and ASS/stem artifacts.

---

## 1. Running `rea-video decompose`

If only an `.mp4` is provided, decompose it first using the local `rea-video` CLI:

```bash
~/rea-video/.venv/bin/rea-video decompose <input.mp4> -o <decomp_dir>
```

### Standard `rea-video` Output Layout

```text
<decomp_dir>/
├── breakdown.json          # Master AST (schema: rea_video.breakdown.v1)
├── VIDEO.md                # High-level markdown summary of production & cuts
├── report.md / report.html # Human-readable breakdown report
├── storyboard.jpg          # Contact sheet of all detected shots
├── packaging/
│   ├── overlays.ass        # Reconstructed v4.00+ ASS styles (huazi, subtitle, label)
│   ├── subtitles.srt       # Spoken transcript timeline
│   └── timeline.json       # Frame-accurate text, sticker, and SFX cue events
├── shots/
│   ├── shot_001_strip.jpg      # Temporal strip per shot
│   ├── shot_001_elements.jpg   # Cropped moving elements inside shot
│   └── shot_001_el_*.jpg       # Individual element crops
├── stems/
│   └── stems/                  # Demucs separated audio stems (vocals.wav, drums.wav, bass.wav, other.wav)
└── video/
    ├── packaging.md        # Detailed packaging & typography notes
    ├── remake.md           # Scene-by-scene replication recipe
    ├── look.md             # Framing, camera, lighting, colour grade
    ├── sound.md            # Audio & stem observations
    └── timeline.md         # Time-indexed event log
```

---

## 2. Parsing `breakdown.json` (`rea_video.breakdown.v1`)

Read `breakdown.json` programmatically to extract the 5 empirical pillars of the reference Short:

### A. Source & Pacing Summary (`summary` & `source`)
* `source.width`, `source.height`, `source.fps`, `source.duration`, `source.aspect_ratio` (expect `9:16`).
* `summary.shots`: Total shot count.
* `summary.avg_shot_s`: Average Shot Length (ASL) in seconds.
  * *Empirical Benchmark:* Gag/montage reels run **2.5s–3.0s ASL** (e.g., *Dumb Ways to Die*: 13 shots in 35.5s = 2.73s ASL); analytical/comparative explainers run **5.8s–6.7s ASL** (e.g., *China vs India*: 6.68s ASL; *Russian Draft*: 5.87s ASL) but trigger internal object/text events every **1.5s–2.0s**.
* `summary.transitions`: Dictionary of transition counts (`{"wipe": 4, "whip": 1, "dissolve": 1, "slide": 2, "spin": 1}`).
* `summary.production_mix`: Ratio of `cg_3d` vs `code_render` vs `real_material`.

### B. Shot-Level Motion & Internal Events (`shots[]` & `production_plan`)
Each item in `shots[]` and `production_plan.code_projects[].scenes[]` exposes:
* `id`, `index`, `start`, `end`, `duration`, `transition_in`, `beats[]`.
* `move`: Camera movement string (e.g., `"push in 3%/s, picture drifts left"`, `"static frame, elements move inside it"`).
* `events[]`: Internal kinetic triggers within a single shot:
  * `t0`, `t1`: Start and end timestamps (seconds).
  * `box`: Normalized `[x, y, w, h]` bounding box (`0.0–1.0`).
  * `kind`: `"appear"`, `"disappear"`, `"change"`.
  * `easing`: `"instant"`, `"linear"`, `"ease_in"`, `"ease_out"`, `"ease_in_out"`.
  * `slide` / `sweep` / `scale`: Direction of graphic entry (`"left"`, `"right"`, `"up"`, `"down"`).
  * `colour`: Dominant hex colour of the animated element.

### C. Packaging & OCR Layers (`packaging` & `packaging/timeline.json`)
`breakdown.json["packaging"]` and `packaging/timeline.json` classify every on-screen text layer by functional role:
* `text_cues` / `timeline.json["text"]`:
  * **Role classification:**
    * `title` / `huazi` (Styled display text): Hook header banners, giant comic counters (`"27"`, `"BIL"`, `"01"`), or stamp overlays (`"X"`, `"NEIN!"`).
    * `label`: Object-tracking badges (`"+-$200B"`, `"1982"`, geo-pins like `"KAZAKHSTAN"`) that move with 3D/2D map elements.
    * `subtitle`: Bottom/center verbatim narration captions (`1–4 words` per card, `~0.7–1.4s` duration).
  * **Spatial & Style Telemetry:** Bounding box `[x, y, w, h]`, `line_height_pct` (typically `4.1%–6.1%` for subtitles, up to `15%–99%` for giant display numbers), fill hex, outline hex, and background box hex.

---

## 3. Stem & Loudness Telemetry (`stems/` + `ffmpeg ebur128`)

When `stems/stems/` (`vocals.wav`, `other.wav`, `bass.wav`, `drums.wav`) is present, measure vocal dominance and SFX spikes with `ffmpeg`:

```bash
# Measure integrated loudness of full mix vs separated vocals and music bed
for f in <video.mp4> <decomp_dir>/stems/stems/vocals.wav <decomp_dir>/stems/stems/other.wav; do
  echo "=== $f ==="
  ffmpeg -hide_banner -nostats -i "$f" -af ebur128=peak=true -f null - 2>&1 | tail -12
done
```

### Empirical Audio Ratios to Extract
1. **Vocal-to-Bed Delta (`LU`):** Calculate `LUFS(vocals) - LUFS(other)`. Viral Infographics Shorts maintain **+13.0 LU to +40.0 LU vocal dominance** (e.g., *China vs India*: Vocals `−15.9 LUFS` vs Music `−29.4 LUFS` = `+13.5 LU`; *Hitler's Body*: forensic dry VO at `−14.6 LUFS` with music at `−56.3 LUFS`).
2. **Dynamic Compression (`LRA`):** Target Loudness Range (LRA) of **1.6 LU to 2.6 LU**—brick-wall vocal presence with zero dead air (`0.0s` silence).
3. **Transition SFX Sync:** Cross-reference `packaging.sfx_alignment` and `shots[].transition_in` timestamps against `other.wav` / `drums.wav` RMS peaks (whip pans at `0.17s–0.70s` paired with `+7 dB` whoosh/thump transients).

---

## 4. Populating Stage 0 in `shorts_session.json`

Write the extracted metrics into `shorts_session.json["rea_telemetry"]`:
* `source_video`: Path or identifier of the decomposed reference Short.
* `duration_s`: Total runtime (`35.0–60.0s`).
* `shot_count`: Number of cuts.
* `avg_shot_s`: Average shot length.
* `internal_event_interval_s`: Mean time between `events[]` + `text_cues[]` (`<= 2.0s`).
* `vocal_dominance_lu`: Measured vocal-to-music delta (`>= 13.0`).
* `archetype`: Selected archetype for the new Short (see `02_retention_mechanics_and_hooks.md`).
* `in_situ_product_footage_pct`: Share of visual shots containing real product/UI or physical footage when covering commercial topics (Nov 2026 anti-slop guard).
* `proper_noun_pronunciation_ledger`: Verified phonetic spellings for real entities before MOSS TTS synthesis (`Beatline Sports` guardrail, `eEQP8D3R7i4`).

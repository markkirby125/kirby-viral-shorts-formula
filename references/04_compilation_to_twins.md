# Module 04: Compilation to Twin Skills (`@shot_list` & Audio Manifests)

Stage 4 compiles the locked Short (`shorts_session.json` + `script.md` + `packaging/overlays.ass`) into deterministic execution manifests for the two sibling production engines:
1. [`../../kirby-coded-motion-studio/SKILL.md`](../../kirby-coded-motion-studio/SKILL.md) (`shots.json` following the `@shot_list` & `@motion_spec` contract)
2. [`../../kirby-local-first-video-pipeline/SKILL.md`](../../kirby-local-first-video-pipeline/SKILL.md) (`audio_manifest.json` following the `@route_table`, `@tts_ledger`, and `-14 LUFS` loudness contract)

Always run `scripts/compile_to_twins.py` to generate both manifests and validate contiguity.

---

## 1. Visual Compilation → `kirby-coded-motion-studio` (`shots.json`)

Every visual beat in `shorts_session.json["beats"]` maps to a `still` row in `shots.json`, and every full-card or placed code graphic maps to an `insert` row.

### Exact `@shot_list` Schema Mapping (`shots.json`)

```json
[
  {
    "id": "s01",
    "engine": "still",
    "seconds": 3.0,
    "start_short": 0.0,
    "start_full": 0.0,
    "in": "short",
    "size": "MS",
    "camera": "level, dynamic push",
    "action": "Dark navy strategic map of Asia with glowing red and yellow contested Himalayan border line. No drawn text in base plate.",
    "acting": "Map border pulses with high-contrast rim light.",
    "characters": [],
    "wardrobe": "",
    "motion": {
      "type": "push",
      "rate": 0.015
    },
    "transition_in": {
      "type": "start",
      "duration": 0.0
    },
    "dialogue": [
      {
        "character": "NARRATOR",
        "line": "If China and India actually go to war, who would win? Let's find out!",
        "sub": "IF CHINA AND INDIA GO TO WAR, WHO WOULD WIN?",
        "at": 0.0
      }
    ],
    "start_frame": "frames/s01.png"
  },
  {
    "id": "iHook01",
    "engine": "insert",
    "template": "dual-lane-hook-card",
    "seconds": 3.0,
    "start_short": 0.0,
    "in": "short",
    "text": [
      "INDIA VS CHINA",
      "WHO WOULD WIN"
    ],
    "style_tokens": {
      "lane_0_bg": "#FFD304",
      "lane_0_fg": "#000000",
      "lane_1_bg": "#FE0000",
      "lane_1_fg": "#FFFFFF"
    },
    "place": {
      "x": 540,
      "y": 240,
      "w": 920
    }
  }
]
```

### Mapping `rea-video` Moves to `@motion_spec`
| `rea-video` / Formula Move | `@motion_spec` JSON | Usage Rule in Shorts |
|---|---|---|
| Fast hook zoom / punch-in | `{"type": "push", "rate": 0.015}` | Default for `s01` Hook (`0.0–3.0s`) and climax shots (`rate` up to `0.03`). |
| Standard narrative push | `{"type": "push", "rate": 0.0075}` | Standard explainer shot (`3.0–6.0s`). |
| Lateral map/scene scan | `{"type": "pan", "dx": 28, "dy": 0}` | Multi-country maps, timelines, or battle lines. |
| 2.5D foreground separation | `{"type": "parallax", "layers": 2, "factor": 1.8}` | Character silhouette over background map/bunker. |
| Impact / explosion / crush | `{"type": "shake", "amp": 18, "hz": 12, "hit_at": 1.2}` | Paired with `-2.6 dBFS` `moss-sfx-v2` impact hit (max 1–2 per Short). |
| Unease / forensic tension | `{"type": "drift", "rate": 0.005, "angle": 15}` | Historical mystery (`forensic_mystery`) and survival (`dilemma_ladder`) shots. |
| Diagrammatic / counter hold | `{"type": "hold"}` | **Only** allowed when an `insert` or ASS slot-counter moves inside the frame every `≤ 2.0s`. |

---

## 2. Audio Compilation → `kirby-local-first-video-pipeline` (`audio_manifest.json`)

The second output of `scripts/compile_to_twins.py` is `<slug>/audio_manifest.json`, which configures the 100% local MOSS audio stack and enforces the empirical loudness/stem telemetry from our decomposed Shorts.
- **Multi-chunk `vo_lines` mastering (`tts_volume_drift_fix`, `agent-kb: yt.prod.rules`):** Split multi-chunk VO strictly on terminal punctuation (`>= 1.5 s` chunks), clean each chunk with `silenceremove` + `speechnorm=e=3:r=0.0001:l=1`, normalize each chunk to `-16 LUFS`, apply 15 ms fades and join with 20 ms `acrossfade`, then run final two-pass `ffmpeg-normalize` to `-14 LUFS / -1.5 dBTP`; never raw `-c copy` concat.

### Exact `audio_manifest.json` Schema
```json
{
  "schema": "kirby.viral_shorts.audio_manifest.v1",
  "project": "india-vs-china-20261113",
  "policy": "local-only (2026-11-07); no cloud TTS/image/video",
  "loudness_contract": {
    "integrated_lufs": -14.0,
    "tolerance_lu": 1.0,
    "true_peak_dbtp_max": -1.0,
    "lra_target_lu": 2.2,
    "vocal_dominance_min_lu": 13.0,
    "music_bed_lufs_target": -28.5
  },
  "narrator_lock": {
    "engine": "moss-tts",
    "fallback_cpu_engine": "kokoro-82m",
    "voice_id": "moss-tts5-soft-2",
    "reference_wav": "/home/paulk/Desktop/YouTube Videos/Fast Evidence/batch-01/narrator-candidates/moss-tts5-soft-2.wav",
    "seed": 42,
    "command_template": "moss-tts -t \"{text}\" -r \"/home/paulk/Desktop/YouTube Videos/Fast Evidence/batch-01/narrator-candidates/moss-tts5-soft-2.wav\" --seed 42 -o \"{out_wav}\""
  },
  "vo_lines": [
    {
      "line_id": "s01-vo",
      "shot_id": "s01",
      "start_s": 0.0,
      "max_duration_s": 3.0,
      "spoken_text": "If China and India actually go to war, who would win? Let's find out!",
      "expected_numbers": [],
      "out_wav": "audio/vo_s01.wav"
    }
  ],
  "sfx_cues": [
    {
      "cue_id": "sfx-001",
      "at_s": 0.0,
      "duration_s": 1.5,
      "engine": "moss-sfx-v2",
      "role": "hook_impact",
      "target_lufs": -21.0,
      "prompt": "Deep cinematic sub-bass impact thump with sharp metallic map ping",
      "command": "moss-sfx-v2 -p \"Deep cinematic sub-bass impact thump with sharp metallic map ping\" -s 2 -o \"audio/sfx_001.wav\""
    },
    {
      "cue_id": "sfx-002",
      "at_s": 3.0,
      "duration_s": 0.4,
      "engine": "moss-sfx-v2",
      "role": "transition_whip",
      "target_lufs": -22.0,
      "prompt": "Fast tight directional whip pan whoosh transition",
      "command": "moss-sfx-v2 -p \"Fast tight directional whip pan whoosh transition\" -s 2 -o \"audio/sfx_002.wav\""
    }
  ],
  "assembly_mix_filter": "apad=whole_dur={duration_s},atrim=end={duration_s},loudnorm=I=-14:TP=-1.5:LRA=11"
}
```

---

## 3. Running `scripts/compile_to_twins.py`

```bash
python3 scripts/compile_to_twins.py <slug>/shorts_session.json --out-dir <slug>
```

### Compiler Validations Performed Automatically
1. **Hook Gate Check:** Rejects compilation (exit 1) if `hook_contract` is missing `spoken_line`, `lane_0_text`, or `lane_1_text`, or if `s01` duration exceeds `3.5s`.
2. **Numeral Hygiene Check:** Scans all `spoken_text` strings for bare decimals (`\d+\.\d+`) and fails if a decimal is not spelled out with its leading zero (`"zero point ..."`).
3. **Cut Velocity & Kinetic Interval Check:** Computes Average Shot Length (`ASL = total_duration / still_shots`). If `ASL > 4.0s`, verifies that every shot `> 4.0s` has internal `insert` or `overlay_events` spaced `<= 2.0s` apart.
4. **Twin File Emission:** Writes `<slug>/shots.json`, `<slug>/audio_manifest.json`, `<slug>/packaging/overlays.ass`, and `<slug>/brief_cards.md`.

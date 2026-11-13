# Module 03: Infographics Visual Packaging Stack & ASS Typography

Viral Shorts use a dense, high-contrast packaging grammar (55–150 text/graphic cues per Short) engineered for instant mobile legibility without sound and zero eye-fatigue with sound. All typography is authored in `1080×1920` (`PlayResX: 1080`, `PlayResY: 1920`) and rendered deterministically via libass (`packaging/overlays.ass`) or code-rendered HTML/PIL inserts.

---

## 1. 9:16 Vertical Safe Zones (`1080×1920`)

Never place critical text where the YouTube Shorts UI (top search bar, right-rail like/dislike/comment icons, bottom channel handle & music ticker) will occlude it:

| Vertical Zone | Y-Pixel Band (`1920px`) | Normalized `y` | Permitted Packaging Layers |
|---|---|---|---|
| **Top UI Buffer** | `0 – 120 px` | `0.00 – 0.06` | Empty margin (status bar / Shorts search icon). |
| **Zone A: Dual-Lane Header** | `120 – 420 px` | `0.06 – 0.22` | Hook stacked banners (Lane 0 Yellow `#FFD304` + Lane 1 Red `#FE0000`), persistent topic pills, or year badges (`1982`). |
| **Zone B: Visual & Counter Arena** | `420 – 1280 px` | `0.22 – 0.67` | Primary subject, map vectors, object-tracking labels (`+-$200B`), and giant slot-machine counters (`27`, `1.4B`). Keep `X: 920–1080 px` clear below `Y = 960 px` for right-rail icons. |
| **Zone C: Kinetic Subtitle Band** | `1280 – 1560 px` | `0.67 – 0.81` | Word-level / chunked verbatim ASS subtitles (`1–4 words` per card, line height `4.1%–6.1%` = `78–115 px`). |
| **Bottom UI Exclusion Zone** | `1560 – 1920 px` | `0.81 – 1.00` | Channel handle, title caption, sound strip. Only full-bleed background art may occupy this zone—never text cards. |

---

## 2. The Infographics Show Colour Palette & Dual-Lane Header Cards

### Universal High-Contrast Colour Tokens

| Token Name | Hex (RGB) | ASS BGR Hex (`&HBBGGRR`) | Functional Role |
|---|---|---|---|
| **Signal Yellow** | `#FFD304` (alt `#FECD02`) | `&H0004D3FF` | **Lane 0 Setup Box / Keyword Highlight Pill** (paired with `#000000` black text). |
| **Crimson Alert** | `#FE0000` (alt `#DE1606`) | `&H000000FE` | **Lane 1 Shock Box / Heavy Text Outline** (paired with `#FFFFFF` white text). |
| **Institutional Cyan** | `#00C8FF` (alt `#A0DEFF`) | `&H00FFC800` | **Date Badges (`1982`, `1990`), Geo-Tags & Institutional Callouts**. |
| **Pure White** | `#FFFFFF` (alt `#FDFDFB`) | `&H00FFFFFF` | Primary subtitle fill and Lane 1 display text fill. |
| **Ink Black** | `#000000` (alt `#1E2122`) | `&H00000000` | Lane 0 text fill, heavy drop-shadow, and `5px–8px` stroke outline. |
| **Parity / Money Green** | `#2D7600` (alt `#73A355`) | `&H0000762D` | Financial/budget callouts (`+-$200B`) and positive stat counters. |

### Dual-Lane Hook Header Specification (`0.0s – 3.0s`)
1. **Lane 0 (Upper Pill, `Y ≈ 190–250`):**
   * `Fontsize: 76–84`, Bold, ALL CAPS.
   * `PrimaryColour: &H00000000` (Black), `OutlineColour: &H0004D3FF` (Yellow `#FFD304`), `BorderStyle: 3` (Opaque Box), `Outline: 10`.
2. **Lane 1 (Lower Shock Banner, `Y ≈ 290–360`):**
   * `Fontsize: 86–98`, Bold, ALL CAPS.
   * `PrimaryColour: &H00FFFFFF` (White), `OutlineColour: &H000000FE` (Red `#FE0000`), `BorderStyle: 3` (Opaque Box) or `BorderStyle: 1` with `8px` red stroke + `4px` black shadow.

---

## 3. Word-Level / Chunked ASS Subtitles (`packaging/overlays.ass`)

Empirical `rea-video` telemetry from *Hitler's Body* (39 cards in 53.7s = `1.37s/card`) and *Russian Draft* (41 cards in 58.7s = `1.43s/card`) establishes two subtitle modes:

### Mode A: High-Density Verbatim Kinetic Subtitles (`forensic_mystery`, `dilemma_ladder`)
* **Chunk Size:** `1 to 4 words` per card (`0.6s–1.5s` duration).
* **Typography:** Heavy geometric sans-serif (`Inter Black`, `Montserrat ExtraBold`, or `Sans`), `Fontsize: 74–86` (`4.1%–5.5%` screen height).
* **Keyword Pill Highlighting:** Within a 3-word chunk, encase the high-salience noun/verb or number in an inline ASS override box or colour shift:
  * Yellow pill (`\3c&H04D3FF&\1c&H000000&`), Red pill (`\3c&H0000FE&\1c&HFFFFFF&`), or Cyan pill (`\3c&HFFC800&\1c&H000000&`).
* **Entrance:** Hard cut (`instant`, `0ms` fade) synced to within `±10ms` of `moss-transcribe` word timestamps.

### Mode B: Low-Subtitle + Heavy Graphic Badge Mode (`comparative_duel`, `episodic_carousel`)
* Used when the center arena carries continuous visual text labels (`25+` object-tracking labels in *China vs India*, `15+` comic counters in *Dumb Ways to Die*).
* Keep bottom subtitles sparse (hook + key transitions only) so the viewer's eye locks onto the animated stat badges and counters in Zone B.

### Standard `overlays.ass` Header Template
```ini
[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: hook_lane0,Sans,80,&H00000000,&H0000FFFF,&H0004D3FF,&H0004D3FF,-1,0,0,0,100,100,2,0,3,12,0,8,40,40,180,1
Style: hook_lane1,Sans,92,&H00FFFFFF,&H0000FFFF,&H000000FE,&H000000FE,-1,0,0,0,100,100,2,0,3,12,0,8,40,40,285,1
Style: sub_word,Sans,78,&H00FFFFFF,&H0000FFFF,&H001E2122,&H80000000,-1,0,0,0,100,100,0,0,1,6,3,2,60,60,380,1
Style: sub_pill_yellow,Sans,78,&H00000000,&H0000FFFF,&H0004D3FF,&H0004D3FF,-1,0,0,0,100,100,0,0,3,10,0,2,60,60,380,1
Style: stat_counter,Sans,260,&H00FEFEFE,&H0000FFFF,&H001E2122,&H00000000,-1,0,0,0,100,100,0,-6,1,8,4,5,0,0,0,1
Style: badge_cyan,Sans,68,&H00000000,&H0000FFFF,&H00FFC800,&H00FFC800,-1,0,0,0,100,100,1,0,3,10,0,8,40,40,150,1
```

---

## 4. Slot-Machine Animated Counters & Object-Tracking Badges

1. **Slot-Machine Number Tickers:**
   * When presenting comparative metrics (`1.4B` population, `$200B` budget, `27` feet, `14` buns), never display a static number for `> 1.5s`.
   * Roll the digits rapidly over `0.4s–0.8s` (`12–24 frames` at `30 fps`) using sequential ASS `Dialogue:` frames (`0.04s` step) or a code-rendered HTML/PIL insert (`template: "slot-counter"`), paired with a `moss-sfx-v2` mechanical tick roll.
2. **Scale-Pop Display Numerals (`huazi`):**
   * In `episodic_carousel` Shorts, scale milestone numbers (`"27"`, `"01"`, `"1982"`) from `120%` to `100%` over `150ms` (`\t(0,150,\fscx100\fscy100)`) tilted at `-6°` to `-9°` (`Angle: -9`).
3. **Reading-Time & Minus-Sign Invariants:**
   * Every card with informational claims must remain fully readable for at least **`0.5s + 0.3s * word_count`**.
   * Always use the true Unicode minus glyph **`−` (`U+2212`)** for negative numbers on cards, never a hyphen `-`.

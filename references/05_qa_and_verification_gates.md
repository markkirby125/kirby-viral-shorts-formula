# Module 05: QA & Verification Gates

Every Short must pass **three deterministic verification gates** before Stage 5 can be marked `done` in `shorts_session.json`. Every gate verdict recorded in `shorts_session.json["checks"]` MUST quote the exact command executed and its integer exit code (`0 = PASS`, `1 = FAIL`, `2 = ERROR`).

---

## Gate 1: Cut Velocity & Kinetic Event Gate

Viral Shorts never allow the screen to stagnate. Even when an analytical Short uses longer base shots (5.8s–6.7s ASL in *China vs India* and *Russian Draft*), internal kinetic events (stat counters, badge slides, keyword pills, whip pans) fire every `1.5s–2.0s`.

### Pass Criteria
A Short passes the Cut Velocity Gate if and only if **both** conditions hold:
1. **Global Pacing:**
   * **Fast Cut Track (`episodic_carousel`):** Average Shot Length (`ASL`) **≤ 4.0s** (target `2.5s–3.2s`), OR
   * **Kinetic Explainer Track (`comparative_duel`, `forensic_mystery`, `dilemma_ladder`):** Base `ASL <= 7.0s` AND maximum gap between kinetic visual triggers (`shots` + `inserts` + `packaging/timeline.json` events) is **≤ 2.0s** across the entire runtime.
2. **Zero Static Stagnation:** Zero shots with `motion.type == "hold"` last longer than `2.0s` without an active animated insert or counter overlay.

### Verification Command
```bash
python3 scripts/compile_to_twins.py <slug>/shorts_session.json --out-dir <slug> --verify-velocity
```
* **Exit `0` (`PASS`):** `ASL <= 4.0s` or max kinetic trigger gap `<= 2.0s`.
* **Exit `1` (`FAIL`):** Prints offending shot IDs and static time windows `> 2.0s`. Remediation: split the stagnant shot or inject an `insert` / ASS counter cue at the midpoint.

---

## Gate 2: Delivery Loudness, True Peak & Vocal Dominance Gate

Shorts compete in a loud, mobile feed. Quiet mixes, clipping peaks, or muddy music beds destroy retention.

### Pass Criteria
1. **Integrated Loudness (`I`):** **−14.0 LUFS ±1.0 LU** (must fall within **[−15.0, −13.0] LUFS**).
2. **True Peak (`TP`):** **≤ −1.0 dBTP** (never clips on mobile DACs).
3. **Vocal Dominance:** Narration stem (`vocals`) integrated loudness must exceed the music bed (`other` / background bed) by **≥ +13.0 LU** (or the mix must be dry forensic VO with music `< −45 LUFS`), and `moss-transcribe` number extraction on every VO take must match the brief's numbers 100%.
4. **Tail Integrity:** Audio stream duration matches video stream duration within **≤ 0.10s** (`apad=whole_dur=$DUR,atrim=end=$DUR,loudnorm=I=-14:TP=-1.5:LRA=11`).

### Verification Commands
```bash
# 1. Preferred house delivery gate (if bin/audio_qa.py is present in workspace)
python3 bin/audio_qa.py <rendered_short.mp4> --min-speech <sec>

# 2. Universal ffmpeg EBU R128 cross-check (always run and log I: and Peak:)
ffmpeg -hide_banner -nostats -i <rendered_short.mp4> -af ebur128=peak=true -f null - 2>&1 | tail -12

# 3. Stream duration & codec delivery check
ffprobe -v error -show_entries format=duration -show_entries stream=codec_name,width,height,r_frame_rate,duration -of json <rendered_short.mp4>
```
* **Exit `0` (`PASS`):** `I` in `[−15.0, −13.0] LUFS`, `Peak <= −1.0 dBFS`, `1080×1920`, `30/1` fps, audio/video delta `<= 0.10s`.
* **Exit `1` (`FAIL`):** Re-run final ffmpeg audio pass with `apad -> atrim -> loudnorm`. Audition in `mpv`, never VLC.

---

## Gate 3: Frame-Exact Card Text & Timing OCR Gate (`check_card_timing.py`)

Every on-screen card declared in `<slug>/brief_cards.md` (or the project brief's card table) must appear at its exact scheduled timestamp and match every token (especially numbers) on native video frames.

### Pass Criteria (`check_card_timing.py` Rules)
1. **Tight Hook & End Card Window:** `HOOK` (`0.0s`) and `END CARD` must be fully drawn at `T` with no slow fade: first readable frame must land inside **`[T − 0.05s, T + 0.10s]`**.
2. **Standard Entrance Card Window:** All middle cards (`FINDING`, `STAT`, `CATCH`, `TIER`) must start their entrance at `T` (entrance `<= 0.50s`) and first read inside **`[T − 0.05s, T + 0.50s]`**.
3. **Exact Number & Token Matching:** Every token containing a digit (`1.4B`, `200`, `1982`, `0.26`) must match OCR 100% exactly.
4. **Minus-Sign (`U+2212`) Source Audit:** Because OCR cannot distinguish a minus sign from a hyphen or drop it, verify `grep -c '−'` between the brief and the composition source (`overlays.ass` / `index.html`) whenever negative values exist.

### Verification Command
```bash
~/rea-video/.venv/bin/python /home/paulk/Desktop/YouTube\ Videos/Fast\ Evidence/check-card-timings-script/check_card_timing.py <slug>/brief_cards.md <rendered_short.mp4> -v
```
* **Exit `0` (`PASS`):** Every card's text and start frame match the brief, and total video duration matches the last card's end time within `±0.25s`.
* **Exit `1` (`FAIL`):** Mismatch list printed (wrong digits, late entrance, or early cut-off). Retime the offending card in `overlays.ass` / `shots.json` and re-render.
* **Exit `2` (`ERROR`):** Tool/environment error (missing `rapidocr`, unreadable file, malformed table). Never treat Exit `2` as `PASS` or `FAIL`—fix the invocation and re-run.

---

## Post-Publish Retention Diagnostic
Log 48 h / 7 d metrics against Dec 2026 thresholds in `agent-kb: kb_get("yt.strategy.shorts_and_launch_playbook")` (Stayed ≥ 70–80%, 0:03 ≥ 80%, 30s+ APV ≥ 70%; avoid 50-view diagnosis, multi-variable edits, or delete-and-reupload).

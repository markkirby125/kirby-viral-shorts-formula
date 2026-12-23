# Dispatcher: Kirby Viral Shorts Formula

Programmatic decoding and construction engine for 30–60s vertical YouTube Shorts (9:16, 1080×1920 at 30 fps). Grounded in empirical `rea-video decompose` telemetry from multi-million-view Infographics Show Shorts (6.6M–11M views), this skill turns raw reference decompositions or topic briefs into deterministic, 100% local production manifests.

> **Ground truth (`agent-kb`):** Call `kb_get("yt.strategy.shorts_and_launch_playbook")` (Dec 2026 retention benchmarks, Kallaway structure, Oct 2026 anti-models, launch hygiene), `kb_get("yt.strategy.dec2026_features_and_posts")` (Shorts 48h cut + 14d recovery check, 2027 3-cut testing preview, Ask YouTube chapters), and `kb_get("yt.prod.rules")` (local voice locks, `tts_volume_drift_fix`, mastering axioms). For channel-level analytics, Collaborations, and Community/Posts ops, route to [`../../kirby-youtube-channel-ops/SKILL.md`](../../kirby-youtube-channel-ops/SKILL.md).

---

## 🎯 Dual Compilation Target (The Twin Skills)

`kirby-viral-shorts-formula` is an upstream **architecture and packaging compiler**. It never calls cloud TTS or generative video models; instead, Stage 4 (`scripts/compile_to_twins.py`) compiles your locked Short into two sibling execution skills:

1. **Visual & Motion Target → [`../../kirby-coded-motion-studio/SKILL.md`](../../kirby-coded-motion-studio/SKILL.md)**
   - Emits `shots.json` (`@shot_list` schema: `id`, `engine`, `seconds`, `start_short`, `size`, `camera`, `action`, `motion`, `dialogue`, `start_frame` / `place` / `template` / `text`).
   - Emits `packaging/overlays.ass` (PlayResX 1080, PlayResY 1920; dual-lane `#FFD304` / `#FE0000` header cards, word-level kinetic subtitles, slot-machine number counters).
   - Enforces `@motion_spec` vocabulary (`push`, `pan`, `parallax`, `shake`, `drift`, `hold`, `xfade`) so every static MOSS plate has continuous kinetic life.

2. **Audio & Loudness Target → [`../../kirby-local-first-video-pipeline/SKILL.md`](../../kirby-local-first-video-pipeline/SKILL.md)**
   - Emits `audio_manifest.json` (`@route_table` + `@tts_ledger` compatible cue sheet).
   - **Narration Lock:** `moss-tts` (`moss-tts5-soft-2` reference clone `-r`, `--seed 42` on GPU ROCm, or local CPU `Kokoro-82M` for fast scratch takes; never `-i` for narrator; all decimals spoken with leading zero, e.g., `"zero point two six"`).
   - **Mix & Loudness Invariants:** Integrated **−14.0 LUFS ±1.0 LU**, True Peak **≤ −1.0 dBTP**, and **≥ +13.0 LU vocal dominance** over the music bed (−15 LUFS VO vs −28 to −30 LUFS bed), punctuated by `moss-sfx-v2` (thumps, whooshes, counter ticks, wipes; sole SFX tool, policy 2026-11-13) synced to transitions.

---

## 🧭 Linear 6-Stage State Machine & Hard Gates

Every run tracks its state in `<slug>/shorts_session.json` (initialized from `templates/shorts_session.json`). A stage **cannot** start until its **Requires (Hard Gate)** holds. Never skip or soften a gate.

| Stage | Name | Requires (Hard Gate) | Reference Module | Writes / Deliverables |
|---|---|---|---|---|
| **0** | **Ingestion & Archetype Selection** | Valid `<slug>` initialized from `templates/shorts_session.json`. Optional `rea-video` dir verified (`breakdown.json` present). | [`01_rea_video_ingestion.md`](01_rea_video_ingestion.md) | `session.json` (`archetype` locked to 1 of 4; baseline metrics extracted in `rea_telemetry`). |
| **1** | **Hook Contract Lock (0.0s–3.0s)** | Stage 0 `done`. All 3 modalities populated: Spoken Hook (≤ 15 words, lands ≤ 2.5s), Dual-Lane Header Text (Lane 0 `#FFD304` + Lane 1 `#FE0000`), and High-Friction Opening Frame. | [`02_retention_mechanics_and_hooks.md`](02_retention_mechanics_and_hooks.md) | `session.json` (`hook_contract` locked, `hook_verified: true`). |
| **2** | **Scripting & Escalation Ladder** | Stage 1 `done`. Total word count 90–150 words (130–145 wpm for 35–58s); decimals spelled out; **Zero-Slop Outro** (ends on punchline, twist, or loop splice—no "like & subscribe"). | [`02_retention_mechanics_and_hooks.md`](02_retention_mechanics_and_hooks.md) | `<slug>/script.md`, `<slug>/brief_cards.md` (card timing table for OCR gate). |
| **3** | **Packaging & Typography Styling** | Stage 2 `done`. Every card obeys 9:16 safe zones (top 15% header, center 60% visual arena, bottom 25% word-sync subs) and reading-time math (`words <= (slot_s - 0.5) / 0.3`). | [`03_packaging_and_typography.md`](03_packaging_and_typography.md) | `<slug>/packaging/overlays.ass`, `<slug>/packaging/timeline.json`. |
| **4** | **Compilation to Twin Skills** | Stage 3 `done`. `scripts/compile_to_twins.py` exits `0` with contiguous shot timings and valid SFX/TTS cue sheets. | [`04_compilation_to_twins.md`](04_compilation_to_twins.md) | `<slug>/shots.json` (`@shot_list`), `<slug>/audio_manifest.json`. |
| **5** | **QA & Verification Gates** | Stage 4 `done` and rendered MP4 produced by twin skills. Must pass Cut Velocity Gate, Loudness Gate, and Card Timing OCR Gate (`exit 0`). | [`05_qa_and_verification_gates.md`](05_qa_and_verification_gates.md) | `session.json` (`qa_gates` all `PASS`, `status: "completed"`). |

---

## 🛠️ Execution Rules

1. **Project Layer Precedence:** Always check the active workspace's `CLAUDE.md` / `AGENTS.md` first (e.g., Fast Evidence's 19.7s study-report overrides vs 35–58s Infographics escalation shorts). Project rules win on conflict.
2. **State Persistence:** After completing each stage, write the full updated `<slug>/shorts_session.json` and log the gate command + exit code in `checks[]`.
3. **Deterministic Compilation:** Never hand-write `shots.json` or `audio_manifest.json` from scratch when `scripts/compile_to_twins.py` can compile them deterministically from `<slug>/shorts_session.json`.
4. **No Soft Passes:** Any gate returning `FAIL` (exit 1) blocks progression. Any tool error (exit 2) is recorded as `ERROR: <reason>` and must be fixed before re-running.

---

## 🔗 Related Skills in the Kirby Ecosystem

* [`../../kirby-coded-motion-studio/SKILL.md`](../../kirby-coded-motion-studio/SKILL.md) — Visual compilation target (`@shot_list`, `@motion_spec`, deterministic ffmpeg/HyperFrames/PIL assembly).
* [`../../kirby-local-first-video-pipeline/SKILL.md`](../../kirby-local-first-video-pipeline/SKILL.md) — Audio compilation target (`@route_table`, `@tts_ledger`, `moss-tts`, `moss-sfx-v2`, `moss-transcribe`, `bin/audio_qa.py`).
* [`../../kirby-yt-faceless-formula/SKILL.md`](../../kirby-yt-faceless-formula/SKILL.md) — Long-form (8+ min) NotebookLM manual conductor workflow.
* [`../../kirby-off-page-seo/SKILL.md`](../../kirby-off-page-seo/SKILL.md) — Off-page community hubs (`Module 26`) & `Instagram Reels` referral loops.
* [`../../kirby-linkable-microsite-factory/SKILL.md`](../../kirby-linkable-microsite-factory/SKILL.md) — Standalone SSR utility link magnets & microsites receiving external social referral traffic.
* [`../../kirby-skills-collection/SKILL.md`](../../kirby-skills-collection/SKILL.md) — Master registry of Kirby skills.

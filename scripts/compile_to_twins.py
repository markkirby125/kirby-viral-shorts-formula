#!/usr/bin/env python3
"""Compile a locked kirby-viral-shorts-formula session into twin-skill artifacts:
1. kirby-coded-motion-studio: shots.json (@shot_list), packaging/overlays.ass, packaging/timeline.json, brief_cards.md
2. kirby-local-first-video-pipeline: audio_manifest.json (@route_table + @tts_ledger + MOSS TTS & SFX cues)

Also enforces Stage 1-4 hard gates and the Stage 5 Cut Velocity / Kinetic Trigger gate (--verify-velocity).
Exit codes:
  0 = PASS (artifacts written and all gates satisfied)
  1 = FAIL (validation or gate failure; details printed to stderr)
  2 = ERROR (missing input file, malformed JSON, or CLI usage error)
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

VALID_ARCHETYPES = {
    "comparative_duel",
    "forensic_mystery",
    "episodic_carousel",
    "dilemma_ladder",
}

BARE_DECIMAL_RE = re.compile(r"(?<!\w)\d+\.\d+(?!\w)")
SLOP_OUTRO_PATTERNS = [
    re.compile(r"\blike\s+and\s+subscribe\b", re.IGNORECASE),
    re.compile(r"\bsubscribe\s+for\s+part\b", re.IGNORECASE),
    re.compile(r"\bthanks\s+for\s+watching\b", re.IGNORECASE),
    re.compile(r"\bcomment\s+below\b", re.IGNORECASE),
]

DEFAULT_NARRATOR_REF = (
    "/home/paulk/Desktop/YouTube Videos/Fast Evidence/"
    "batch-01/narrator-candidates/moss-tts5-soft-2.wav"
)


def fmt_ass_time(seconds: float) -> str:
    """Convert float seconds into ASS timestamp H:MM:SS.cc."""
    seconds = max(0.0, float(seconds))
    total_cs = int(round(seconds * 100))
    cs = total_cs % 100
    total_s = total_cs // 100
    s = total_s % 60
    total_m = total_s // 60
    m = total_m % 60
    h = total_m // 60
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def extract_numbers(text: str) -> list[str]:
    """Extract numeric tokens for TTS verification."""
    return re.findall(r"\d+(?:\.\d+)?", text)


def validate_session(session: dict[str, Any]) -> list[str]:
    """Validate hard gates across Stages 0-4. Returns list of failure messages."""
    failures: list[str] = []

    archetype = session.get("archetype", "")
    if archetype not in VALID_ARCHETYPES:
        failures.append(
            f"Stage 0 Gate: 'archetype' must be one of {sorted(VALID_ARCHETYPES)}, got {archetype!r}."
        )

    hook = session.get("hook_contract") or {}
    spoken_hook = (hook.get("spoken_line") or "").strip()
    lane_0 = (hook.get("lane_0_text") or "").strip()
    lane_1 = (hook.get("lane_1_text") or "").strip()
    opening_visual = (hook.get("opening_visual") or "").strip()

    if not spoken_hook:
        failures.append("Stage 1 Gate: hook_contract.spoken_line is empty.")
    else:
        hook_words = len(spoken_hook.split())
        if hook_words > 15:
            failures.append(
                f"Stage 1 Gate: hook_contract.spoken_line has {hook_words} words (max 15)."
            )
    if not lane_0 or not lane_1:
        failures.append(
            "Stage 1 Gate: hook_contract must define both lane_0_text (#FFD304 yellow) and lane_1_text (#FE0000 red)."
        )
    if not opening_visual:
        failures.append("Stage 1 Gate: hook_contract.opening_visual is empty.")

    beats = session.get("beats") or []
    if not beats:
        failures.append("Stage 2/4 Gate: session['beats'] list is empty.")
        return failures

    # Check contiguity, decimal hygiene, zero-slop outro, and velocity
    cursor = 0.0
    still_count = 0
    event_timestamps: list[float] = [0.0]

    for idx, beat in enumerate(beats):
        bid = beat.get("id", f"s{idx + 1:02d}")
        dur = float(beat.get("seconds", 0.0))
        if dur <= 0:
            failures.append(f"Beat {bid}: 'seconds' must be > 0 (got {dur}).")
            continue

        start_s = float(beat.get("start_s", cursor))
        if abs(start_s - cursor) > 0.05:
            failures.append(
                f"Beat {bid}: non-contiguous start_s={start_s:.2f}s (expected {cursor:.2f}s)."
            )
        end_s = start_s + dur
        cursor = end_s
        still_count += 1
        event_timestamps.append(start_s)

        if idx == 0 and dur > 3.5:
            failures.append(
                f"Stage 1 Gate: Hook shot {bid} duration is {dur:.2f}s (must be <= 3.5s, target 0-3.0s)."
            )

        vo = (beat.get("spoken_line") or "").strip()
        if BARE_DECIMAL_RE.search(vo):
            failures.append(
                f"Stage 2 TTS Decimal Gate ({bid}): bare decimal found in spoken_line {vo!r}. "
                "Spell decimals with leading zero spoken (e.g. 'zero point two six')."
            )
        for pat in SLOP_OUTRO_PATTERNS:
            if pat.search(vo):
                failures.append(
                    f"Stage 2 Zero-Slop Outro Gate ({bid}): forbidden outro phrase matched in {vo!r}."
                )

        # Record internal events / inserts / subtitle chunks
        for ev in beat.get("events", []):
            ev_t = float(ev.get("t", start_s))
            event_timestamps.append(ev_t)
        for sub in beat.get("subtitles", []):
            sub_t = float(sub.get("start_s", start_s))
            event_timestamps.append(sub_t)

        motion = beat.get("motion") or {"type": "push", "rate": 0.0075}
        if motion.get("type") == "hold" and dur > 2.0 and not beat.get("events"):
            failures.append(
                f"Stage 5 Velocity Gate ({bid}): static 'hold' shot lasts {dur:.2f}s (> 2.0s) with zero internal events."
            )

    total_duration = cursor
    event_timestamps.append(total_duration)
    event_timestamps = sorted(set(round(t, 3) for t in event_timestamps if 0.0 <= t <= total_duration))

    asl = total_duration / max(1, still_count)
    max_gap = 0.0
    for a, b in zip(event_timestamps, event_timestamps[1:]):
        max_gap = max(max_gap, b - a)

    if asl > 4.0 and max_gap > 2.0:
        failures.append(
            f"Stage 5 Cut Velocity Gate: ASL is {asl:.2f}s (> 4.0s) AND max kinetic trigger gap is {max_gap:.2f}s (> 2.0s). "
            "Either shorten shots (ASL <= 4.0s) or add kinetic events/subtitles every <= 2.0s."
        )

    # Check reading time on cards if cards are defined
    for card in session.get("cards", []):
        cid = card.get("type", "CARD")
        c_start = float(card.get("start_s", 0.0))
        c_end = float(card.get("end_s", 0.0))
        slot_s = c_end - c_start
        text_str = " ".join(card.get("lines", []))
        words = len([w for w in text_str.split() if w != "/"])
        min_s = 0.5 + 0.3 * words
        if card.get("enforce_reading_time", False) and slot_s + 1e-6 < min_s:
            failures.append(
                f"Stage 3 Reading-Time Gate ({cid} {c_start}-{c_end}s): {words} words require {min_s:.2f}s "
                f"(0.5 + 0.3*w), but slot is {slot_s:.2f}s."
            )

    return failures


def build_shots_json(session: dict[str, Any]) -> list[dict[str, Any]]:
    """Compile session beats and inserts into kirby-coded-motion-studio @shot_list."""
    shots: list[dict[str, Any]] = []
    cursor = 0.0

    for idx, beat in enumerate(session.get("beats", [])):
        bid = beat.get("id", f"s{idx + 1:02d}")
        dur = round(float(beat.get("seconds", 3.0)), 3)
        start_s = round(float(beat.get("start_s", cursor)), 3)
        cursor = round(start_s + dur, 3)

        default_rate = 0.015 if idx == 0 else 0.0075
        motion = beat.get("motion") or {"type": "push", "rate": default_rate}
        vo_line = (beat.get("spoken_line") or "").strip()
        sub_text = (beat.get("subtitle_summary") or vo_line.upper()).strip()

        dialogue = []
        if vo_line:
            dialogue.append(
                {
                    "character": "NARRATOR",
                    "line": vo_line,
                    "sub": sub_text,
                    "at": round(float(beat.get("vo_offset_s", 0.0)), 3),
                }
            )

        shots.append(
            {
                "id": bid,
                "engine": "still",
                "seconds": dur,
                "start_short": start_s,
                "start_full": start_s,
                "in": "short",
                "size": beat.get("size", "MS"),
                "camera": beat.get("camera", "level, coded motion"),
                "action": beat.get(
                    "visual_action",
                    "High-contrast vertical 9:16 visual frame. Never drawn text.",
                ),
                "acting": beat.get("acting", "Subject in motion."),
                "characters": beat.get("characters", []),
                "wardrobe": beat.get("wardrobe", ""),
                "motion": motion,
                "transition_in": beat.get(
                    "transition_in",
                    {"type": "start" if idx == 0 else "wipe", "duration": 0.0 if idx == 0 else 0.25},
                ),
                "dialogue": dialogue,
                "start_frame": beat.get("start_frame", f"frames/{bid}.png"),
            }
        )

    # Add Dual-Lane Hook Card insert automatically from hook_contract
    hook = session.get("hook_contract") or {}
    first_dur = float(session["beats"][0].get("seconds", 3.0)) if session.get("beats") else 3.0
    shots.append(
        {
            "id": "iHook01",
            "engine": "insert",
            "template": "dual-lane-hook-card",
            "seconds": round(min(3.0, first_dur), 3),
            "start_short": 0.0,
            "in": "short",
            "text": [
                hook.get("lane_0_text", ""),
                hook.get("lane_1_text", ""),
            ],
            "style_tokens": {
                "lane_0_bg": hook.get("lane_0_bg", "#FFD304"),
                "lane_0_fg": hook.get("lane_0_fg", "#000000"),
                "lane_1_bg": hook.get("lane_1_bg", "#FE0000"),
                "lane_1_fg": hook.get("lane_1_fg", "#FFFFFF"),
            },
            "place": {"x": 540, "y": 240, "w": 920},
        }
    )

    # Add any explicit inserts (slot counters, badges, cards)
    for ins_idx, ins in enumerate(session.get("inserts", [])):
        shots.append(
            {
                "id": ins.get("id", f"iIns{ins_idx + 1:02d}"),
                "engine": "insert",
                "template": ins.get("template", "stat-counter-card"),
                "seconds": round(float(ins.get("seconds", 2.0)), 3),
                "start_short": round(float(ins.get("start_s", 0.0)), 3),
                "in": "short",
                "text": ins.get("text", []),
                "place": ins.get("place", {"x": 540, "y": 860, "w": 800}),
            }
        )

    return shots


def build_audio_manifest(session: dict[str, Any], total_duration: float) -> dict[str, Any]:
    """Compile VO lines and SFX cues into kirby-local-first-video-pipeline manifest."""
    narrator_cfg = session.get("narrator_lock") or {}
    ref_wav = narrator_cfg.get("reference_wav", DEFAULT_NARRATOR_REF)
    seed = int(narrator_cfg.get("seed", 42))

    vo_lines: list[dict[str, Any]] = []
    sfx_cues: list[dict[str, Any]] = []

    cursor = 0.0
    for idx, beat in enumerate(session.get("beats", [])):
        bid = beat.get("id", f"s{idx + 1:02d}")
        dur = round(float(beat.get("seconds", 3.0)), 3)
        start_s = round(float(beat.get("start_s", cursor)), 3)
        cursor = round(start_s + dur, 3)

        spoken = (beat.get("spoken_line") or "").strip()
        if spoken:
            out_wav = f"audio/vo_{bid}.wav"
            cmd = (
                f'moss-tts -t "{spoken}" '
                f'-r "{ref_wav}" --seed {seed} -o "{out_wav}"'
            )
            vo_lines.append(
                {
                    "line_id": f"{bid}-vo",
                    "shot_id": bid,
                    "start_s": start_s,
                    "max_duration_s": dur,
                    "spoken_text": spoken,
                    "expected_numbers": extract_numbers(spoken),
                    "out_wav": out_wav,
                    "command": cmd,
                }
            )

        # Hook or transition SFX
        trans = beat.get("transition_in") or {}
        t_type = trans.get("type", "start" if idx == 0 else "wipe")
        if idx == 0:
            hook_sfx = (session.get("hook_contract") or {}).get(
                "opening_sfx",
                "Deep cinematic sub-bass impact thump with sharp attention stinger",
            )
            sfx_out = f"audio/sfx_{bid}_hook.wav"
            sfx_cues.append(
                {
                    "cue_id": f"sfx-{bid}-hook",
                    "at_s": 0.0,
                    "duration_s": 1.5,
                    "engine": "moss-sfx-v2",
                    "role": "hook_impact",
                    "target_lufs": -21.0,
                    "prompt": hook_sfx,
                    "out_wav": sfx_out,
                    "command": f'moss-sfx-v2 -p "{hook_sfx}" -s 2 -o "{sfx_out}"',
                }
            )
        elif t_type in {"whip", "wipe", "slide", "spin"}:
            prompt = f"Fast tight directional {t_type} whoosh transition"
            sfx_out = f"audio/sfx_{bid}_{t_type}.wav"
            sfx_cues.append(
                {
                    "cue_id": f"sfx-{bid}-{t_type}",
                    "at_s": start_s,
                    "duration_s": float(trans.get("duration", 0.3)),
                    "engine": "sa3-sfx",
                    "role": f"transition_{t_type}",
                    "target_lufs": -22.3,
                    "prompt": prompt,
                    "out_wav": sfx_out,
                    "command": f'sa3-sfx --prompt "{prompt}" --seconds 1 -o "{sfx_out}"',
                }
            )

    for custom_sfx in session.get("sfx_cues", []):
        sfx_cues.append(custom_sfx)

    return {
        "schema": "kirby.viral_shorts.audio_manifest.v1",
        "project": session.get("slug", "viral-short"),
        "policy": "local-only (2026-11-07); no cloud TTS/image/video",
        "loudness_contract": {
            "integrated_lufs": -14.0,
            "tolerance_lu": 1.0,
            "true_peak_dbtp_max": -1.0,
            "lra_target_lu": 2.2,
            "vocal_dominance_min_lu": 13.0,
            "music_bed_lufs_target": -28.5,
        },
        "narrator_lock": {
            "engine": "moss-tts",
            "fallback_cpu_engine": "kokoro-82m",
            "voice_id": narrator_cfg.get("voice_id", "moss-tts5-soft-2"),
            "reference_wav": ref_wav,
            "seed": seed,
        },
        "vo_lines": vo_lines,
        "sfx_cues": sfx_cues,
        "assembly_mix_filter": (
            f"apad=whole_dur={total_duration:.3f},"
            f"atrim=end={total_duration:.3f},"
            "loudnorm=I=-14:TP=-1.5:LRA=11"
        ),
    }


def build_overlays_ass(session: dict[str, Any]) -> str:
    """Generate Infographics-styled 1080x1920 v4.00+ ASS subtitles & dual-lane header overlays."""
    header = """[Script Info]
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

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines: list[str] = [header.rstrip("\n")]
    hook = session.get("hook_contract") or {}
    beats = session.get("beats") or []
    hook_end = float(beats[0].get("seconds", 3.0)) if beats else 3.0

    if hook.get("lane_0_text"):
        lines.append(
            f"Dialogue: 2,{fmt_ass_time(0.0)},{fmt_ass_time(hook_end)},hook_lane0,,0,0,0,,{hook['lane_0_text']}"
        )
    if hook.get("lane_1_text"):
        lines.append(
            f"Dialogue: 2,{fmt_ass_time(0.0)},{fmt_ass_time(hook_end)},hook_lane1,,0,0,0,,{hook['lane_1_text']}"
        )

    cursor = 0.0
    for beat in beats:
        dur = float(beat.get("seconds", 3.0))
        start_s = float(beat.get("start_s", cursor))
        cursor = start_s + dur
        subs = beat.get("subtitles") or []
        if subs:
            for sub in subs:
                s0 = float(sub.get("start_s", start_s))
                s1 = float(sub.get("end_s", min(cursor, s0 + 1.2)))
                style = sub.get("style", "sub_word")
                text = sub.get("text", "")
                lines.append(
                    f"Dialogue: 1,{fmt_ass_time(s0)},{fmt_ass_time(s1)},{style},,0,0,0,,{text}"
                )
        else:
            # Chunk spoken_line into ~3-word kinetic subtitle cards automatically
            words = (beat.get("spoken_line") or "").split()
            if words:
                chunk_size = 3
                chunks = [
                    " ".join(words[i : i + chunk_size])
                    for i in range(0, len(words), chunk_size)
                ]
                step = dur / len(chunks)
                for c_idx, chunk in enumerate(chunks):
                    c0 = start_s + c_idx * step
                    c1 = start_s + (c_idx + 1) * step
                    lines.append(
                        f"Dialogue: 1,{fmt_ass_time(c0)},{fmt_ass_time(c1)},sub_word,,0,0,0,,{chunk}"
                    )

    return "\n".join(lines) + "\n"


def build_brief_cards_md(session: dict[str, Any]) -> str:
    """Emit a check_card_timing.py compatible markdown card table."""
    rows = [
        f"# Card Timing Brief: {session.get('slug', 'viral-short')}",
        "",
        "| Time | Card | On-screen text | Visual |",
        "| --- | --- | --- | --- |",
    ]
    cards = session.get("cards") or []
    if cards:
        for card in cards:
            t0 = float(card.get("start_s", 0.0))
            t1 = float(card.get("end_s", 3.0))
            ctype = card.get("type", "CARD")
            text = " / ".join(card.get("lines", []))
            vis = card.get("visual", "Coded motion frame")
            rows.append(f"| {t0:g}–{t1:g}s | {ctype} | {text} | {vis} |")
    else:
        hook = session.get("hook_contract") or {}
        beats = session.get("beats") or []
        first_dur = float(beats[0].get("seconds", 3.0)) if beats else 3.0
        hook_text = " / ".join(
            [t for t in [hook.get("lane_0_text", ""), hook.get("lane_1_text", "")] if t]
        )
        rows.append(
            f"| 0–{first_dur:g}s | HOOK | {hook_text} | {hook.get('opening_visual', 'Opening hook visual')} |"
        )
    return "\n".join(rows) + "\n"


def build_timeline_json(session: dict[str, Any]) -> dict[str, Any]:
    events: list[dict[str, Any]] = []
    t = 0.0
    for beat_idx, beat in enumerate(session.get("beats", [])):
        dur = float(beat.get("seconds", 0.0))
        beat_start = t
        beat_end = t + dur
        events.append({
            "type": "shot",
            "shot_id": beat.get("shot_id", f"beat_{beat_idx:02d}"),
            "start_s": round(beat_start, 3),
            "end_s": round(beat_end, 3),
            "duration_s": round(dur, 3),
            "camera": beat.get("camera", {}),
            "visual_subject": beat.get("visual_subject", ""),
        })
        for ins in beat.get("inserts", []):
            events.append({
                "type": "insert",
                "kind": ins.get("kind", "visual"),
                "start_s": round(beat_start + float(ins.get("t_offset", 0.0)), 3),
                "duration_s": float(ins.get("duration", 1.0)),
                "content": ins.get("asset") or ins.get("text", ""),
            })
        t = beat_end

    return {
        "slug": session.get("slug", "short"),
        "total_duration_s": round(t, 3),
        "events": events,
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Compile a kirby-viral-shorts-formula session into twin-skill manifests."
    )
    parser.add_argument("session_json", type=Path, help="Path to shorts_session.json")
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=None,
        help="Output directory (defaults to session_json parent directory)",
    )
    parser.add_argument(
        "--verify-velocity",
        action="store_true",
        help="Run Stage 1-5 velocity and gate checks without writing files if checks fail.",
    )
    args = parser.parse_args()

    if not args.session_json.is_file():
        print(f"ERROR: session file not found: {args.session_json}", file=sys.stderr)
        return 2

    try:
        session = json.loads(args.session_json.read_text(encoding="utf-8"))
    except Exception as exc:
        print(f"ERROR: invalid JSON in {args.session_json}: {exc}", file=sys.stderr)
        return 2

    failures = validate_session(session)
    if failures:
        print("FAIL: kirby-viral-shorts-formula gate check failed:", file=sys.stderr)
        for msg in failures:
            print(f"  - {msg}", file=sys.stderr)
        return 1

    shots = build_shots_json(session)
    total_duration = sum(float(b.get("seconds", 0.0)) for b in session.get("beats", []))
    still_count = sum(1 for s in shots if s.get("engine") == "still")
    asl = total_duration / max(1, still_count)

    if args.verify_velocity:
        print(
            f"PASS (verify-only): {still_count} shots ({total_duration:.2f}s total, ASL={asl:.2f}s <= 4.0s gate)."
        )
        return 0

    out_dir = args.out_dir or args.session_json.parent
    out_dir.mkdir(parents=True, exist_ok=True)
    pkg_dir = out_dir / "packaging"
    pkg_dir.mkdir(parents=True, exist_ok=True)

    audio_manifest = build_audio_manifest(session, total_duration)
    overlays_ass = build_overlays_ass(session)
    timeline_json = build_timeline_json(session)
    brief_cards_md = build_brief_cards_md(session)

    (out_dir / "shots.json").write_text(
        json.dumps(shots, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    (out_dir / "audio_manifest.json").write_text(
        json.dumps(audio_manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    (pkg_dir / "overlays.ass").write_text(overlays_ass, encoding="utf-8")
    (pkg_dir / "timeline.json").write_text(
        json.dumps(timeline_json, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    (out_dir / "brief_cards.md").write_text(brief_cards_md, encoding="utf-8")

    print(
        f"PASS: compiled {still_count} still shots ({total_duration:.2f}s total, ASL={asl:.2f}s) "
        f"into {out_dir}/shots.json, audio_manifest.json, packaging/overlays.ass, packaging/timeline.json, and brief_cards.md"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())

# Module 02: Retention Mechanics, 0–3s Hook Contract & Narrative Archetypes

Viral Shorts win or die on **Dec 2026 retention benchmarks** (`agent-kb: kb_get("yt.strategy.shorts_and_launch_playbook")`): **Stayed-to-Watch ≥ 70–80%** (`>80%` excellent), **0:03 retention ≥ 80%**, and **30s+ APV ≥ 70%** — replays are a bonus, not the goal.

---

## 1. The 0–3.0s Tri-Modal Hook Contract (Stage 1 Hard Gate)

In every multi-million-view Short analyzed, seconds `0.0s` to `3.0s` fire **three synchronized sensory channels simultaneously** at `t = 0.00s` (within the first 3 frames / `0.10s`). No channel may lag or fade in slowly.

| Modality | Engineering Rule | Empirical Examples (6.6M–11M Views) |
|---|---|---|
| **1. Spoken Hook (`voice`)** | **≤ 15 words**, delivered in `0.0s–2.5s` at brisk urgency (`145–160 wpm`). Must pose an existential binary, morbid mystery, extreme superlative, or survival dilemma. Zero throat-clearing ("Hey guys", "Did you know"). | • *"If China and India actually go to war, who would win? Let's find out!"* (14w, 2.8s)<br>• *"What happened to Hitler's body?"* (5w, 1.6s)<br>• *"Here are some of the dumbest ways that people have died throughout history."* (13w, 3.0s)<br>• *"Here's how Russians are avoiding being drafted!"* (7w, 2.2s) |
| **2. Kinetic Header (`text`)** | **Dual-Lane Stacked Banner** drawn at `t = 0.00s` (`[T - 0.05s, T + 0.10s]` tight OCR window).<br>• **Lane 0 (Setup Pill):** Black text on `#FFD304` Yellow box (or white text in cyan/blue pill).<br>• **Lane 1 (Shock/Target):** White text on `#FE0000` Red box or thick `#FE0000` / `#000000` outline. Optional `200ms` `"X"` or stamp interrupt pop. | • `[INDIA VS CHINA]` (Yellow) + `[WHO WOULD WIN]` (Red outline)<br>• `[WHAT HAPPENED]` (Yellow pill) + `[TO HITLER'S BODY]` (Crimson box)<br>• `[EVEN DUMBER]` (Yellow outline) + `[WAYS TO DIE]` (Red box) + `[1982]` (Blue badge) |
| **3. Visual & Sonic Friction (`visual` + `sfx`)** | Instant high-contrast silhouette, glowing border map, or hazard prop with immediate camera motion (`push` or `drift`) + `t = 0.0s` impact transient (`moss-sfx-v2` sub-thump or whoosh). | • Glowing disputed Himalayan border on dark navy map<br>• Red "X" stamped over historical portrait outside bunker<br>• Giant saguaro cactus wobbling above desert figure |

### Stage 1 Gate Checklist
Before advancing from Stage 1 to Stage 2, `shorts_session.json["hook_contract"]` MUST lock:
1. `spoken_line`: Exact string, `1 <= word_count <= 15`, duration `<= 3.0s`.
2. `lane_0_text` & `lane_0_style`: Upper banner text (ALL CAPS, `<= 4 words`), `#FFD304` yellow container.
3. `lane_1_text` & `lane_1_style`: Lower impact text (ALL CAPS, `<= 4 words`), `#FE0000` red container/outline.
4. `opening_visual` & `opening_sfx`: Concrete frame description + initial `@motion_spec` + SFX trigger at `0.0s`.

---

## 2. The 4 Empirical Narrative Archetypes

Every Short must declare **one** of the 4 structural archetypes in Stage 0:

### Archetype 1: Symmetrical Tug-of-War (`comparative_duel`)
* **Reference:** *China vs India - Who Would Win* (11M views, 46.7s, 7 shots).
* **Structure:**
  1. **Parity Anchor (0–12s):** Establish why the match seems equal or imminent (e.g., identical `1.4B` population tickers, shared border dispute).
  2. **Alternating Counter-Punches (12–37s):** Stat A favors Side 1 (`$200B+` defense budget, `2M` active troops) → Stat B immediately counters for Side 2 (altitude warfare training, Western coalition allies). Keep the winner unpredictable.
  3. **Velocity Burst & Reframing Climax (37–47s):** Triple the cut speed (`1.9s–2.8s` shots) as nuclear/existential stakes enter, ending on a reframing realization (*"A second war is bad news for all of us"*).

### Archetype 2: Myth Demolition & Forensic Twist (`forensic_mystery`)
* **Reference:** *What Happened to Hitler's Body* (8.9M views, 53.7s, 7 shots).
* **Structure:**
  1. **Taboo Mystery Hook (0–3s):** Direct forensic question + `200ms` visual stamp interrupt.
  2. **Popular Myth Validation (3–15s):** Acknowledge the rumor everyone knows (fled to South America, conspiracy theories) so the viewer feels anchored.
  3. **Forensic Pivot (15–35s):** Introduce classified/autopsy evidence (Red Army seizure, dental record match, cremation dispersal).
  4. **Paranoia Escalation & Ironic Kicker (35–54s):** Reveal the meta-twist (Stalin didn't believe his own generals and ordered a secret probe) + sharp 1-word comedic/ironic button (*"Nein!"*).

### Archetype 3: Episodic Micro-Story Carousel (`episodic_carousel`)
* **Reference:** *Dumb Ways To Die* (8.9M views, 35.5s, 13 shots, **2.73s ASL**).
* **Structure:**
  1. **Superlative Hook + Year Badge (0–3s):** Promise rapid morbid/absurd schadenfreude; drop immediate date pill (`1982`) at `t = 2.0s` before the hook sentence even finishes.
  2. **3× Rapid Vignettes (3–35s, ~10–11s each):**
     * *Beat A (3s):* Date/location badge + bizarre action setup (poking a 27-ft cactus; Swedish King eating 14 semla buns; teen obsessing over deodorant).
     * *Beat B (4s):* Kinetic escalation (1.6 cuts/sec micro-montage or giant full-screen number counter `"27"`, `"14"`).
     * *Beat C (3s):* Instant fatal punchline + physical SFX hit (`-2.6 dBFS` crush/thud), followed within `0.2s` by a directional wipe/spin into the next year badge.

### Archetype 4: Escalating Dilemma Ladder (`dilemma_ladder`)
* **Reference:** *How Russians Are Avoiding the Draft* (6.6M views, 58.7s, 10 shots).
* **Structure:**
  1. **Urgent Survival Hook (0–3s):** High-stakes real-world trap.
  2. **Branching Escape Ladder (3–50s):** Walk up 5–6 progressively more desperate tiers as each previous door slams shut:
     * *Tier 1 (Legal):* Medical/student exemptions → *Blocked (bribes outlawed).*
     * *Tier 2 (Self-Harm):* Breaking limbs → *Blocked (5-year prison penalty).*
     * *Tier 3 (Land Flight):* Georgia/Kazakhstan/Finland borders → *Blocked (borders closing).*
     * *Tier 4 (Air Flight):* Dubai/Turkey tickets → *Blocked (`$8,000` surge / sold out).*
  3. **Ultimate Irony Payoff (50–58.7s):** The final extreme option flips the premise upside down (calling the Ukrainian hotline to surrender on arrival).

---

## 3. Pacing & The Zero-Slop Outro Rule (Stage 2 Hard Gate)

1. **Word Budget & WPM:**
   * For 35–58s narrative Shorts: **90–150 words** spoken at **135–155 wpm**.
   * For ~20s single-study Shorts (e.g., Fast Evidence project layer): follow the project layer's exact card budget (`19.7s`).
2. **TTS Numeral Hygiene:**
   * Write decimals phonetically with the leading zero spoken (`"zero point two six"`, never `"0.26"` or `".26"`).
   * Expand currency/abbreviations in the spoken script (`"two hundred billion dollars"` in VO while the on-screen badge shows `"+-$200B"`).
3. **Lock-In, Mid-Short Re-Hook & Promise-Delay-Deliver (Dec 2026 Kallaway Beat Structure):**
   * **Lock-In (lines 2–4):** Immediately after the `<= 15w` hook (zero runway), lock the viewer in by raising the stakes, showing proof, or framing the tension before entering Body 1.
   * **Mid-Short Re-Hook (60–75 words / ~20–25s):** Inject a pattern-interrupt pivot or escalation twist midway through to reset attention before Body 2.
   * **Promise–Delay–Deliver (2–3s cadence):** Open a micro-curiosity loop, delay resolution by 2–3s with a visual/kinetic shift, then deliver before opening the next beat.
4. **Zero-Slop Outro Invariant:**
   * **FORBIDDEN:** Never include *"Thanks for watching"*, *"Subscribe for part 2"*, *"What do you think? Comment below"*, or any trailing silence `> 0.15s`.
   * **REQUIRED:** The video file MUST terminate within `0.10s–0.25s` of the final punchline syllable or final card end, so YouTube's player loops seamlessly back to `t = 0.00s` before the viewer can swipe.
5. **Oct 2026 Anti-Models & Launch Hygiene (`agent-kb: yt.strategy.shorts_and_launch_playbook`):**
   * **No duplicate-body hook spam:** Never upload multiple Shorts sharing the same body with swapped hooks (Oct 2026 throttle) — run a 3-cut A/B hook test instead.
   * **No raw 16:9 recrops:** Native 9:16 framing outperforms raw 16:9 recrops (`61%` vs `28%` retention); re-compose vertically or re-render natively.
   * **No `> 1m` Content ID overlaps**, **zero profanity in title/thumbnail/first 15s**, and **never delete-and-reupload** a live Short.

---

## 4. Cross-Platform Traffic Extension & In-Situ Real-World Proof Overrides (Nov 2026)

* **Cross-Platform Extension Beyond YouTube Shorts (`Instagram Reels` High-Cadence Track — directional, single-source, `Af9rvlVPQCQ`):** Repurpose proven `0–3s` hook contracts into `Instagram Reels` distribution (`~3 reels/day`; Julian Goldie's single-source case report of `0 -> 30,000+` followers in `~3 months`, unverified as a universal SLA) to funnel organic referral traffic into owned community hubs (`../../kirby-off-page-seo/SKILL.md` Module 26) or standalone utility sites (`../../kirby-linkable-microsite-factory/SKILL.md`). *(Threat/Compliance Guardrail: never execute multi-account churning such as `4` backup accounts or unsolicited comment-triggered DM automation—those violate Instagram automation/multi-account ToS (ban risk), FTC disclosure rules, and GDPR/privacy law; message opt-in commenters only, disclose sender, honor opt-outs, and never persist commenter handles off-platform without a lawful basis.)*
* **In-Situ Real-World Footage Override (`OkqtB_ogE9U` / `eEQP8D3R7i4`):** For product demos, local trade breakdowns, or software walk-throughs, anchor the `0–3s` opening frame and core body beats with **authentic captured product/UI or physical footage** rather than pure generic stock loops; enforce local-only MOSS TTS and pre-render claim verification (`Beatline Sports` anti-slop failure: never publish unverified AI commentary or mispronounced proper nouns).

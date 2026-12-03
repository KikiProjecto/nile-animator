# Historical What-If — videos 6–10 production contract

Updated December 3, 2026 from the user's camera, audio and clean-screen corrections. The user authorized building videos 6–10 after reference study and this workflow update. BMC remains paused. Episodes 1–5, their speech, checked engine files and delivered exports remain preserved.

## Reference evidence and limits

Source: `../references/Dead Internet Theory： Are You the Only Human Online？.mp4`, SHA-256 `f706cab5f29456bae0fc007107ba9ac2f5939b4dbb7a882bf25f9ababd664afc`.

- Container: 158.874 seconds, 1080×1920, 30 fps; full soundtrack decoded locally at its original speed.
- Visual review: 40 representative frames covering the full runtime, 12 opening frames and 48 sequential camera samples from eight windows across 8–153 seconds. Evidence is under `workflow-videos-06-10/reference-review/`. This is a full-runtime survey plus sampled motion review, not a claim of continuous human playback or universal mastery.
- Offline automatic transcription: 411 word events, approximately 155.22 words/minute over the container; complete 30-second windows range from 138 to 170 words/minute. Longest recognized inter-word gap: 0.78 seconds. First recognized word: 0.00 seconds; mixed-track energy above −40 dBFS: 0.04 seconds. Mixed audio energy is not isolated voice onset. See `reference-audio-analysis.json` for words, timestamps, methods and caveats.
- No human listening was available. Automatic recognition can mishear words or boundaries. Reference claims were not adopted as historical facts. No voice cloning, downloaded models, external transcription, copied characters, footage or script.

## Audio and timing

1. Keep the reviewed English story wording and generic stock cast. Use the existing checked local Kokoro route and completed-take cache. Generation speed is exactly 1.0; do not use faster/slower fallback takes or stretch/compress recorded speech.
2. Aim for the reference's conversational continuity, roughly 140–170 spoken words/minute across a substantial speech passage, rather than imposing that rate on a one-word response. Measure actual takes and report the result. If a passage is unnaturally slow/fast, revise the performance or staging; never conceal it with playback-speed processing.
3. Build a sample-accurate speech ledger first. Use measured audible trims only when they preserve every spoken sample/word; translate all word times by the identical offset, retaining the original take and provenance. Opening audible speech should begin within 0.15 seconds; test the voice stem separately from score/SFX.
4. No automatic 320 ms speech delay per scene, 4.6-second scene floor, equal-duration beat blocks, or 49.5-second film floor. Do not stretch a short script with idle animation. Plan the picture around the chosen natural recording, with anticipation and contact overlapping speech where appropriate.
5. Use short phrase/turn pauses, normally about 0.12–0.35 seconds. A speech-free gap above 0.60 seconds needs a named, visible action or reaction and an individual timing check. Preserve intentional punchline/reaction space without adding a generic wait after every line.
6. Speech onset, visible speaking, semantic subtitle onset and word highlight share the selected take's timebase. Foley follows actual contact and material; it does not get quantized to the next scene or placed before its cause. Review decoded final AAC windows as well as the premaster.
7. Complete soundtrack: clear voices, subdued licensed instrumental, scene-appropriate ambience and synchronized Foley. Retain asset/licence/Content ID provenance. Target about −16 LUFS integrated and true peak at or below −1.5 dBTP in final AAC; measure rather than assume. No standalone stock delivery.

## Camera and acting grammar drawn from the reference

| Reference sample | Observed method | Original-film application |
| --- | --- | --- |
| Opening 0–6 s | Phone detail travels into a readable wider space and foreground action | Begin on the hero predicament; expand the same live take to show its cause/context |
| 8–11 s | Group composition gives way to a close reaction | Establish both actors, then emphasize a thought or response |
| 26–29 s | Wide computer space pushes into a detail and changes viewpoint | Motivate detail inserts from a gaze/point; return to legible geography |
| 44–47 s | Foreground structures and a moving lateral reveal create depth | Truck past authored scenery while protecting the acting/contact plane |
| 62–65 s | Lateral travel reveals adjacent comparison objects | Reveal a visual consequence across the set, without constant orbiting |
| 86–89 s | Old focus gives way to the next location/idea | Transition on meaning and retain eye trace; do not reset the opening take |
| 108–111 s | Establishing view pushes toward an entrance, then reorients | Use destination-led moves with a readable landing |
| 134–137 s | Wide stage moves into a decisive detail | Emphasize the payoff only after its causal action is visible |
| 150–153 s | Detail, actor reaction and wider consequence alternate | Let reactions land; vary shot size rather than pulse the same camera move |

Every new beat needs a subject, shot size/viewpoint, motivated path/aim/lens, finite acceleration/braking, landing and action envelope. Preserve screen direction and hand/prop ownership. Do not expose the flat edges of drawn actors with uncontrolled orbits. Camera motion alone never satisfies character/action coverage.

## Live thumbnail and overlay lifecycle

- Native frame zero is the thumbnail and already contains moving actors/props, a compelling predicament and short English hook/title text in negative space clear of faces/hands/hero prop. No inserted still, black lead-in, held poster or opening cut/reset.
- Hook/title leaves over the continuing take during 2.40–2.95 seconds. FICTIONAL WHAT-IF and the place/incident name leave just after it during 2.70–3.20 seconds. Show fiction/context clearly at the opening; keep the same disclosure in delivered notes.
- At and after 3.20 seconds, **only subtitle overlays remain**. No persistent header, episode name, location, incident title, fiction badge, footer or watermark is introduced. Physical story-prop writing can remain when essential to the scene; it cannot become a fixed screen label.
- Compute visibility from absolute film time. Test just before/at/after exit, each subsequent beat and randomized/reverse seeks. Verify actual decoded final frames, not merely a visibility variable. Opening motion must continue while type exits.

## Batch and source boundaries

| Episode | Reviewed story | Required visible payoff |
| --- | --- | --- |
| 6 — aqueduct | Send the Senior Duck | Cup/duck misunderstanding, supported giant duck reveal and attempted lift |
| 7 — Bayeux workshop | One Tiny Revision | Original fictional embroidery/paper studies, escalating figure scale and fresh roll |
| 8 — Eiffel | Could You Move the Tower? | Photographer moves; tourist follows; mark, hat and shutter reaction stay readable |
| 9 — Bell | Your Call Is Important | Nearby doorway, connected wire, literal device holding and mistaken knock |
| 10 — Rosetta | Choose Your Language | Three writing bands, two-language/three-script distinction and dictionary payoff |

Use isolated `*-batch2` renderer/engine/audio/finishing files and new episode directories. The original `scripts.json` remains the reviewed text authority; a separate authorization record activates episodes 6–10 without rewriting the released batch's frozen source. Natural measured runtimes replace the legacy planned 52-second placeholder. Keep native 1080×1920/30 fps, original 2.5D drawn actors with depth-aware contact arms in lit mesh sets; do not claim volumetric 3D characters.

## Release gates

- Exact story/line coverage; cached-take identity; generation speed 1.0 and no audio time scaling; translated word/sample timing when trimmed; no unexplained long speech gaps.
- Per-beat visible before/action/result, plausible support/contact/transfer, camera action-envelope clearance and deterministic forward/reverse seeking.
- Live hook frame zero, moving next frame, uninterrupted thumbnail-to-story take, clean post-opening overlays and word-synced readable captions.
- Rendered native proof frames and sequential motion samples before full export, then complete final-file decode, frame/stream/A–V checks, no unintended frozen/black gaps, non-silent speech/music/SFX and measured AAC loudness/true peak.
- Inspect final MP4-derived contacts, openings, label-exit frames and hardest actions. Track visual, automatic timing, human listening, continuous human playback and user acceptance separately; never mark unavailable checks passed.
- Copy only verified final MP4s, decoded frame-zero thumbnails, SRTs, notes and verification to `/home/kiki/Outputs/nile-outputs/` under unique names with matching SHA-256 and preserved manifest entries. No publishing or external-person messages.

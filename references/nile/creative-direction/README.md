# Nile creative direction and craft standard

This is the working bridge between Nile's content, cinematography, animation, 3D and sound references. Read it before planning a new film, then load the matching source entrypoints. It supplements [ANIMATOR_WORKFLOW.md](../ANIMATOR_WORKFLOW.md); the current user brief, permissions, complete soundtrack and final-output gates remain authoritative.

## Choose the job before choosing the effect

Record the audience, their starting knowledge or feeling, one clear promise, intended response, genre, language, runtime, format, actual 2D/2.5D/3D technique and renderer. Choose one main content mode and at most one supporting mode from [content.md](content.md). A comedy can teach; a sales film can tell a story. Neither needs every writing formula or motion effect at once.

Use the installed sources recorded in [sources.json](sources.json) and the exact user-named resources in [resource-map.md](resource-map.md). Read source bodies, not only their titles. Keep a project's engine revision and authored look unless the user requests a change. A newer guide is not an automatic dependency upgrade.

## Direct every beat across departments

Maintain a project shot ledger with these fields:

| Field | Decision to record |
| --- | --- |
| Beat and viewer change | What becomes understood, felt, expected or surprising? |
| Words and evidence | Exact dialogue/narration, factual source or explicit fiction/demo label. |
| Before, action, result | Observable cause, performance and consequence; the shot must earn its place. |
| Character objective | What they want, notice, attempt and react to; not just an emotion adjective. |
| Prop/contact ownership | Attachment owner, shared contact, transfer frame, release and support. |
| Camera | Shot size, position/path, aim, lens, start/end state, purpose and landing hold. |
| Environment | Scale, near/mid/far staging, action clearance, landmarks, materials and light direction. |
| Motion hierarchy | Lead action, supporting reactions, material lag and intentional stillness. |
| Timing | Measured words, anticipation, contact/peak, reaction and settle; timing status must be explicit. |
| Sound | Speech, ambience, music cue, physical SFX and intentional quiet. |
| Caption | Semantic phrase, actual onset, safe region and intended reading hold. |
| Continuity and proof | Axis, eyeline, world/prop state, checks and the hardest rendered proof. |

Start with a locked-camera performance block. Add the camera when it improves comprehension or emotion. Use [camera-motion.md](camera-motion.md) for coverage and [three-dimensional-craft.md](three-dimensional-craft.md) for scene and rig construction. Camera drift, particles and changing captions do not substitute for promised character action.

## Rewrite in separate passes

1. **Meaning:** one clear premise, coherent cause/effect, an earned payoff and a useful ending.
2. **Truth:** trace factual assertions, mark counterfactuals and demos, preserve conditions and uncertainty.
3. **Performance:** turn emotional labels into gaze, choices, posture, contact and reactions.
4. **Voice:** read aloud, vary sentence rhythm, preserve an established voice; remove generic claims without inventing experience.
5. **Picture:** test whether the viewer can follow the core action with sound off. Supplementary narration may still carry ideas that cannot be shown literally.
6. **Sound:** test whether speech and sound tell a coherent story with picture off; describe any unavailable listening review.
7. **Timing:** lock timing to the actual chosen recording; do not accelerate an entire performance to rescue an oversized script.

For hooks, compare three genuinely different approaches, such as visible consequence, character predicament and a precise question. Pick for relevance, clarity, truth and delivery potential. These comparisons are editorial decisions, not predictions of views or conversion.

## Quality gates before expensive rendering

- **Story:** the opening promise has a payoff; transitions follow meaning; an ending changes or completes something.
- **Acting:** silhouettes and gaze read; weight, support and prop ownership remain plausible; reactions have time to register.
- **Camera:** moves reveal useful information, preserve action and land deliberately. Check all action extremes, not just resting poses.
- **Environment:** near/mid/far separation supports the focal subject; no accidental tangent, float, collision or empty reveal.
- **3D:** scene graph, units, axes, rig baseline, PBR/color handling, lighting/shadows and render backend have specific evidence.
- **Edit:** screen direction, eyelines and visual state survive cuts; speech can continue across visual cuts when appropriate.
- **Sound:** narration, selected music, ambience and causal SFX form a complete mix. Sample-peak checks do not replace integrated loudness and true-peak measurement.
- **Readability:** inspect native output and a small portrait/landscape preview; captions avoid faces, hands and decisive contact.
- **Export:** source-bound checks, random/reverse seeks, full final decode, A/V agreement and final-container picture/motion/audio checks remain required.

Failures of contact, story coverage, framing, missing speech or rights are release blockers. Fix the relevant span and preserve earlier accepted work. Record artistic review, numerical checks, listening and user acceptance separately.

## Soundtrack direction and Pixabay

Use suitable free Pixabay music, background ambience and SFX for requested films, starting with already cached, licensed project/library assets. Choose by dramatic function and speech space; a recognizable song or meme recording is not automatically reusable. Check the individual asset page, current licence, permitted context and any Content ID registration. Retain URL, author, access date, licence/certificate when available, file hash and edits in project attribution. Do not claim a certificate exists when it does not.

Embed licensed assets into the finished audiovisual work. Do not redistribute standalone stock files in delivery/source bundles or treat the entire Pixabay catalogue as universally cleared. Never promise a platform will not issue a claim. See the [Pixabay licence summary](https://pixabay.com/service/license-summary/) and [full terms](https://pixabay.com/service/terms/); recheck for the specific production.

Design separate speech, score, ambience, Foley, impact and transition buses. Music follows the emotional arc and ducks around measured speech. Place transients at actual contacts; leave room for a punchline or reveal instead of filling every gap. Inspect final AAC, not only the pre-encode WAV.

For local voice production, read [KOKORO_VOICE_WORKFLOW.md](../KOKORO_VOICE_WORKFLOW.md). Keep the checked model resident during a recording session, reuse exact completed takes through the request-hash adapter, and preserve audio/settings/word-time provenance. The API's model, pipeline and voice caches are distinct from completed-audio caching. Tuning is disabled; weighted stock mixing does not clone a person. Review the actual performance and mix; model-derived timing is not independent transcription or human listening.

## Progressive study and honest readiness

For a new technique, isolate its hardest action into a small original exercise before a full film: mechanism/contact, camera reveal, material/lighting, rig/retargeting or sound timing. Record what was read, tried, rendered, measured, visually reviewed and still untested. Transfer the successful method into the project; do not transfer unverified runtime claims.

The exercises in [practice.md](practice.md) are planning and evaluation examples. They are not new rendered films. Neither reading a guide nor passing a structural checker establishes universal mastery, natural acting, audience laughter or production readiness on every renderer/device. Improve the standard through actual production findings and user feedback.

No upstream installer, telemetry beacon, cloud upload, paid service, automatic update or publishing step is authorized by these references. Keep existing native 2D/2.5D/3D, media rights, model consent and central delivery rules intact.

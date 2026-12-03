# Nile workflow integration — December 2, 2026

**Installed, integrated and checked, with the limits below.**

The original `nile-creative-direction` skill is registered and installed at revision 1. Nile's standing instructions and production workflow now route writing, camera/scene motion, 3D craft and voice production through it. The original nine production stages, full soundtrack, proof-shot, final-file and central-delivery gates remain in place.

## Creative and technical coverage

- **Content:** 20 modes, including sales, product explainers, tutorials, story, comedy, parody, history/science, mood, trailers and emotional work. Separate evidence, voice, performance and timing passes.
- **Cinematography:** 32 camera/mechanics/treatment choices, including dolly, truck, crane, orbit, optical/dolly zoom, rack focus, tracking and motivated shake. Acting, contact ownership, continuity and full action-envelope framing come before decoration.
- **3D:** environments, geometry, PBR/color, lighting, rigs/IK, physics, animation tracks, R3F ownership, glTF/cloning, resource cleanup, backend/version checks and measured performance. Newer Three.js examples do not upgrade existing projects automatically.
- **Sound:** local Kokoro narration plus suitable cleared Pixabay music/ambience/SFX. Preserve per-asset rights and Content ID records; stock audio is embedded into the finished film rather than redistributed separately.

All **16 named resources** have routes. Existing stickman, CloudAI, Artem, HyperFrames and Lemo sources were reused. Five new pinned documentation reference packs were added; two already stored copywriting sources were linked. The catalog now contains **405 named entries / 398 distinct sources**. Study records cover 41 selected snapshot files, 43 local source records and 22 Kokoro mechanism files. The 200 stored snapshot documents were not all studied or executed.

## Kokoro is ready for local technical use

An isolated CPU service is available only at `127.0.0.1:8880`, with manual start/stop and no boot autostart. Source and model hashes passed. The inventory lists **72 voice packs**; actual tests cover `af_heart`, `am_fenrir`, the weighted blend `af_bella(2)+af_sky(1)`, and captioned speech.

The integrated request path is: exact script → voice/normalization → phonemes → model duration/pitch/noise prediction → waveform → checked timing/container → cached project take → Nile cue/captions → complete film mix. The mechanism guide distinguishes the API's model/pipeline/voice caches from completed-audio caching and explains concurrency, encoding and reference-tuning gates.

`kokoro_narration.py` keeps request-hash takes, original response audio, actual word timing and configuration/voice provenance. A strict check caught streamed WAV sentinel lengths; the adapter now repacks the container without changing PCM samples and requires strict decoding before completing a take.

The final adapter check produced **4.962125 seconds** of original test speech with **15 timed spoken words**. Strict decoding, unchanged PCM, script-word matching, cue offsets and invalid-timing rejection passed. A repeated use made **no new TTS request**. The one short passage took **3.445419 seconds** to generate; different setup passages took 10.67–23.04 seconds for about 9.45 seconds of speech. These observations do not establish a universal throughput improvement.

## Checked integration

Source/model/catalog hashes, all 16 resource routes, 80 local links and installed-skill/source equality passed. Changed Python tools compiled. Independent final review returned **No issues**. Sarajevo revision 2 and the delivered WWII film still match their recorded SHA-256 values; neither was rebuilt.

## Limits

Human listening, acting/pronunciation quality, other languages and long production load remain unchecked. **Reference tuning is disabled; no personal recording was supplied or cloned.** Kokoro's experimental reference mechanism is similarity tuning, not an exact-cloning promise. The practice films remain unrendered plans, and new WebGPU/R3F/physics/Skia paths require project-specific tests. Installation and source study do not establish universal mastery or guarantee audience response.

## Working entrypoints

- [Integrated direction guide](/home/kiki/OpenBot/Agents/agent-8d7d073d-b718-4c28-bc8c-3819e3194d51/creative-direction/README.md)
- [Kokoro mechanism and production workflow](/home/kiki/OpenBot/Agents/agent-8d7d073d-b718-4c28-bc8c-3819e3194d51/KOKORO_VOICE_WORKFLOW.md)
- [Kokoro start/status/stop and client operations](/home/kiki/OpenBot/Agents/agent-8d7d073d-b718-4c28-bc8c-3819e3194d51/tools/kokoro-runtime/README.md)
- [Named-resource map](/home/kiki/OpenBot/Agents/agent-8d7d073d-b718-4c28-bc8c-3819e3194d51/creative-direction/resource-map.md)
- [Production workflow](/home/kiki/OpenBot/Agents/agent-8d7d073d-b718-4c28-bc8c-3819e3194d51/ANIMATOR_WORKFLOW.md)

Local writes include the new guides, skill/reference wrappers, refreshed catalogs, isolated Kokoro environment/model/cache, test takes and verification records. The service was left healthy and manually managed. No existing film was replaced, and nothing was published or sent outside the requested local workflow.

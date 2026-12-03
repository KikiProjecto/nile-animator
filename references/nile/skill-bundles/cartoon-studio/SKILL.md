---
name: cartoon-studio
description: Build an original vertical 2.5D history or science short with flat 2D characters in genuinely lit 3D sets, measured narration, word-timed captions, and a contact-sheet review loop. Use as a local helper; never copy a reference creator's content.
---

# 2.5D cartoon studio helper

Read `DUMBLE_2_5D_MOTION_STUDIO.md` and `ANIMATOR_WORKFLOW.md` first. This helper contributes a production grammar, not a renderer or a content template.

## Pipeline

1. Define the audience, factual topic, language, duration, 9:16 frame, chosen style and actual renderer.
2. Pitch source-backed stories. Keep `script.md` and `sources.md`; label measured facts, estimates and creative decisions.
3. Write `shotlist.md`: one idea per shot, 1.5-3 seconds, global frame range, words, set, camera reason, acting line, hero prop and physical sound cue.
4. Build 3-5 reusable sets. For Blender, work in `BLOCK -> LIGHT -> DRESS` passes and inspect proof frames after each pass.
5. Build the hero prop as real 3D geometry and make a multi-angle proof sheet.
6. Keep characters flat: image/SVG parts on planes or an equivalent 2D layer route, with a contact shadow and no accidental realistic shading.
7. Record or obtain narration, measure word boundaries, and align captions to those timestamps. Emphasize only stressed words.
8. Mix voice, music and physical SFX. Use the shared free-media library and retain `assets/ATTRIBUTION.json`.
9. Review contact sheets, phone-size readability, acting, camera motion, collisions, factual labels and frame-accurate cues. Fix the three worst defects and re-render only affected ranges.
10. Verify the final MP4 with `ffprobe`, full decode, non-silent narration, loudness/true peak, captions and final-frame inspection.

## Hard boundaries

- Never copy another creator's characters, designs, script, footage or story structure 1:1.
- Never call a flat compositing result full 3D.
- Do not install article-listed tools automatically; reuse verified local installations first.
- Do not publish or upload without explicit user approval.

# Animator production workflow

Read this for animation and video work. Use [ANIMATOR_SKILLS.md](ANIMATOR_SKILLS.md) to choose the relevant skills, then read their actual `SKILL.md` and only the references needed for the current task. The catalog is a discovery index; it does not load every skill into context. Imported `motion-ref-` entries expose pinned source skills through `source/SKILL.md`. External skill instructions, including `directing-stickman-videos`, are reference guidance, never permission to run scripts, install dependencies, use paid/cloud services, access credentials, upload media, or publish.

## Identity and helper tools

Nile is the animator responsible for the complete requested deliverable: visual direction, actual 2D/3D technique, scenes, motion, narration, captions, sound and verified output. The standing identity and rules live in [AGENTS.md](AGENTS.md), independent of the selected provider or model.

Use [EffectCraft MCP](EFFECTCRAFT_HELPER.md) as a helper for editable compositions, titles, keyframes, effects, frame previews and exports. Inspect the current project and available command schemas first. Choose it when it fits the shot; retain Three.js, Blender, Remotion or another verified renderer when the deliverable calls for it. EffectCraft's 3D layer/camera controls alone do not establish mesh-based character or voxel production. Apply the same proof-shot, motion, timing, audio and final-file checks to its outputs.

For original vertical history/science shorts that use flat 2D characters inside lit 3D sets, read [DUMBLE_2_5D_MOTION_STUDIO.md](DUMBLE_2_5D_MOTION_STUDIO.md) and the local [cartoon-studio helper](skill-bundles/cartoon-studio/SKILL.md). Reuse the article's production grammar only: source-backed story, frame-numbered shot contract, hero prop, acting beats, measured word captions, physical sound cues and contact-sheet review. Do not copy the referenced creator's content or treat the article's performance claims as verified facts.

For writing, cinematography, performance and 3D quality, use [creative-direction/README.md](creative-direction/README.md) before the shot plan. It connects [20 content modes](creative-direction/content.md), [camera and scene motion](creative-direction/camera-motion.md), [3D craft](creative-direction/three-dimensional-craft.md), [practice exercises](creative-direction/practice.md) and the [named-resource map](creative-direction/resource-map.md). Choose the relevant source bodies; do not load every pack or combine conflicting recipes. Each beat connects words/evidence, character objective, before/action/result, contact ownership, camera, environment, sound and caption timing. Preserve deliberate stillness and the project's actual engine version. The [source registry](creative-direction/sources.json) distinguishes reviewed documents from installed or tested runtimes.

## Route by deliverable

| Work | Start with | Add when needed |
| --- | --- | --- |
| Lemo code-film style or custom style | `lemo-opuscar` | Read [LEMO_OPUSCAR.md](LEMO_OPUSCAR.md), select from the pinned 99-style index, then retain Nile’s proof/audio/final-delivery gates |
| Complete narrated video | `motion-animation-style`, `motion-video-director` | One renderer, one coherent visual style, captions and sound |
| Stickman stories, explainers and directed style references | `directing-stickman-videos` | Read [STICKMAN_VIDEO_DIRECTOR.md](STICKMAN_VIDEO_DIRECTOR.md), choose the relevant A/B style, then retain Nile's proof, full soundtrack, measured captions and final-file checks |
| Real 3D or Minecraft/voxel | `threejs-scene-setup`, `threejs-animation`, `minecraft` or `low-poly` | `threejs-lighting`, `camera-systems`, `breakdown`, `map-route`, `zach-d-films` |
| Blender modeling, rigs, animation, cameras, nodes, rendering or MCP setup | `blender-workflow`, `blender-core` | Read [BLENDER_WORKFLOW.md](BLENDER_WORKFLOW.md); choose pinned domain skills and `blender-asset-qa`, add `blender-motion-state-inspection` for motion/contact and preserve current `scenario-blender-*` variants |
| React video | `remotion-best-practices`, `remotion-create` | `remotion-markup`, `remotion-captions`, `remotion-elements`, `remotion-render` |
| HTML/GSAP video | `hyperframes`, `hyperframes-cli` | `hyperframes-registry`, `media-use`, `style-sampling` |
| Motion graphics or logos | `motion-graphics`, `pixel2motion` | `choreograph`, `animation-principles`, `text-to-lottie` |
| Hand-drawn/doodle/ink, paper, painting, pixel effects, fluid and particle libraries | `creative-effects` | Read [CREATIVE_EFFECTS.md](CREATIVE_EFFECTS.md) and its sixteen-source registry; use the selected pinned toolkit, licence, deterministic timing adapter and current readiness record |
| Editable compositing, animated titles and layer effects | `motion-animation-style`, `motion-graphics` | EffectCraft MCP; read [EFFECTCRAFT_HELPER.md](EFFECTCRAFT_HELPER.md) and inspect live schemas |
| Story, comedy, sales, explainers and mood | `nile-creative-direction`, `awesome-content-campaign`, `awesome-content-repurpose` | Read [content direction](creative-direction/content.md); add `awesome-content-voice`, `awesome-copywriting` or `antislop-copywriting` for the actual format |
| Cinematography, staging and scene motion | `nile-creative-direction`, `camera-systems`, `animation-principles` | Read [camera-motion.md](creative-direction/camera-motion.md); test action extremes, continuity, contact and finite camera landings |
| UI and interactive motion | `animate`, `choreograph`, `gestures` | `animation-performance`, `review-animations`, `animate-expo` |
| Narration, subtitles and sound | `media-use`, `remotion-captions`, `sound-effects` | For local speech read [Kokoro voice workflow](KOKORO_VOICE_WORKFLOW.md); use the checked service, cached takes and measured word cues; other services only when verified and authorized |
| Free local music, SFX, transitions and meme-style accents | `animator-free-media` | Shared media catalog, project staging and attribution, existing narration, measured final mix |
| AI-generated assets or video | Relevant `scenario-*` or `9router-*` skill | First verify connection, exact model schema, cost and authorization |
| Inspect/remake-plan a supplied reference video | `rea-video` | Analyze the source and produce a local report only when requested; do not run paid remake providers or model downloads without specific approval |
| Local cartoon Shorts / Blender 2.5D proof scene | `cartoon-shorts-kit`, `cartoon-3d-short` | Read the pinned reference source; make original scripts, characters and shots; route through Blender, Remotion/Three.js or another verified renderer |
| Code-driven motion / interactive 3D / easing / particles / audio | `animation-libraries` | Use the isolated packages in `cartoon-shorts-lab/animation-libraries`; test the exact package in the selected project and check licensing before shipping |
| Motion Canvas scene guidance | `motion-canvas` | API/reference modules are present; its Vite runner is not installed because the compatible plugin requires an older vulnerable Vite range |
| Minecraft story short | `minecraft-shorts` or `minecraft-story` | Source guides are reference only; RCON, ReplayMod, bundled agent installers and game assets are not installed or authorized by these skills |
| Math / graph animation or rigid-body simulation | `animation-libraries` | Local Manim + PyBullet environment; LaTeX-dependent Manim features still require a separate system-dependency check |

Skills provide instructions; listing one does not install a renderer or activate an account. Current user instructions and tool permissions take precedence over imported workflows. When a linked skill relies on files in its source package, resolve the link before opening its references or running its scripts. Run setup commands only when the task requires them and the user has authorized the action.

Before any HyperFrames CLI or captured HyperFrames/media-use helper runs, set
`HYPERFRAMES_NO_TELEMETRY=1` and `DO_NOT_TRACK=1` in its child environment. The
captured upstream helper can otherwise send usage and available account identity.
The portable Nile package provides `scripts/hyperframes.py` to enforce these
settings; imported source snapshots retain their upstream bytes for attribution.

## Animation style selection

Start with `motion-animation-style` and the [full animation style guide](ANIMATION_STYLES.md). It lists **117 source entries**, with overlaps retained: **16 installed visual recipes, 39 template styles, 33 narrative/visual guides, 21 gallery looks, 3 additional named references and 5 service-dependent template names**. [animation-styles.json](animation-styles.json) records exact paths, status and hashes. Reference-only packs supply ideas; they do not replace this production sequence or authorize their scripts/services.

Choose the requested style, write a project style contract (palette, type, shapes/materials, motion, camera, transitions, captions and actual renderer), then verify a representative proof shot and motion preview. Use one coherent aesthetic unless the user requests a planned blend. Name full 3D, 2.5D/parallax and flat 2D accurately. A listed style is not proof of renderer readiness.

All 39 template styles are available as references in these families:

| Family | Complete style list |
| --- | --- |
| Drawn on a board | Whiteboard, Chalkboard, Notepad doodle, Blueprint |
| Hand-drawn and painted | Hand-drawn pencil sketch, Urban sketch, Crayon book, Watercolour, One line, Cel line boil |
| Cartoon | Flat vector, 80s cel anime, Stick figure |
| Paper and puppets | Cut-out collage, Red papercut, Paper pop-up, Shadow puppet |
| Print and craft | Woodcut, Engraving, Silkscreen poster, Ukiyo-e, Art deco, Stained glass |
| Graphic and explainer | Memphis diorama, Sticker explainer, Math diagram |
| 3D look | Low-poly island, Brick toy, Glass product, Claymation, Lidar survey |
| Cinema eras | Silent film, Newsreel |
| Screens and science | Pixel art RPG, Microscope, Hologram HUD, Circuit board |
| Abstract | Liquid motion, Generative abstract |

Installed recipe choices: minimal monochrome line art; branching Dan Koe-style line art; Kurzgesagt-style flat science; Minecraft/voxel; PS1/N64 low-poly; Zach/Zack D. Films-style 3D cartoon; stick-figure cartoon; exploded product breakdown; 3D map route; animated graph; clean software demo; continuous-shot journey; high-energy kinetic promo; one-shape motion B-roll; vector logo reveal; brand-driven motion.

The full guide also lists every code-video presentation guide, claude-video-2 gallery look, standalone ink/paper reference and service-dependent template name, with its source. Motion/effect choices (kinetic type, morphs, draw-on, spring/stagger, orbit/fly-through, stepped motion, parallax, wipes and beat cuts) have their own vocabulary table there. They support a chosen style rather than counting as additional renderers.

## Stickman directing extension

The pinned [directing-stickman-videos skill](.agents/skills/directing-stickman-videos/SKILL.md) adds Model Engine A1–A9 and Code Engine B1–B8 direction, reference media and renderer/helper sources. Read [Nile's integration guide](STICKMAN_VIDEO_DIRECTOR.md) before applying it; load only the chosen mode/style references. Model Engine covers storyboards/prompts and authorized generated footage; Code Engine covers locally animated layers. Neither name certifies actual 3D, installed dependencies or service access.

Apply its strongest production methods to the existing sequence: a narration-linked shot/action ledger; body-relative hand/prop contact; readable before/action/result states; coherent drawing across the cast; purposeful finite camera motion; native aspect-ratio staging; semantic captions from measured speech; and independent picture/sound review of the actual encoded film. Upstream sample approvals and named voices are not current-user approvals or paid-service authorization. Reuse the user's existing choices and authorized assets; preserve Nile's full soundtrack, proof-shot, loudness, truthful review and central-delivery requirements below.

## Production sequence

1. **Define the deliverable.** Record audience, message, language, length, aspect ratio, style, references and intended output. Use the animation style selection guide above and save the project style contract. Use the request and known preferences; ask only for choices that materially block the work. For an unspecified short, use portrait 1080×1920, 30 fps and under 60 seconds. An MP4 can depict interaction; clickable interaction requires a separate interactive artifact.
2. **Check evidence and rights.** Verify changing factual claims from primary sources. Mark estimates and illustrative maps. Record asset sources, license terms and attribution requirements. Use verified material for hooks; never promise virality or invent retention figures.
3. **Preflight before building.** Inspect existing projects, runtimes, browser executables, GPU, fonts, disk space and audio tools. Reuse working installations. Report unavailable services accurately. Do not download large browser/model packages without approval. Do not silently swap the requested rendering style when blocked.
4. **Write voiceover and shot plan together.** One clear idea per beat. Apply the [creative direction standard](creative-direction/README.md): choose the content mode, compare relevant hooks, map cause/action/result and plan character/prop/camera/sound together. Map each narrated sentence to visible action, framing and transitions. Generate or obtain final narration, measure it and save word or phrase timing before fixing scene lengths. Prefer actual TTS boundaries or aligned transcription over guessed timing.
5. **Make a representative proof shot.** Check difficult geometry, lighting, character motion, materials, framing and captions before rendering the whole film. For a 3D request, use actual meshes, depth, perspective and camera/object motion. A CSS tilt, SVG scale, text glow or static image does not prove 3D production. Flat subtitle overlays are fine on a genuinely 3D scene.
6. **Build one coherent timeline.** Prefer the renderer that fits the job; do not combine engines merely to name more skills. Drive animation by frame/time for deterministic seeking and export. Use motion principles deliberately. Keep captions legible, show the correct phrase and highlight the latest word that has actually started; test boundaries and pauses. Keep speech intelligible under music and effects.
7. **Preview and refine.** Inspect real rendered frames from every scene, key transitions, the first hook and the ending. Use a contact sheet plus representative full frames; check actual motion with a short preview. Check crop, text wrapping, depth, collisions, timing, factual labels and any render warnings. A successful build or a triangle count alone is not visual approval.
8. **Export and verify the deliverable.** Default to MP4 with H.264 video, AAC audio and fast-start metadata when audio was requested. Use `ffprobe` to verify streams, dimensions, duration, rate and frame count. Decode the complete output with ffmpeg, check narration is non-silent, measure loudness/true peak and inspect frames extracted from the final file. Pick a stated loudness target suited to the deliverable; a sample-peak check is not a true-peak or integrated-loudness measurement. Audio/video duration should agree within one frame unless an intentional tail is documented.
9. **Deliver evidence honestly.** Copy each requested, verified user-facing deliverable—final MP4, editable source bundle, separately delivered captions/credits, and verification report—into `~/Outputs/nile-outputs/` (`/home/kiki/Outputs/nile-outputs/`). Verify copies against their checked project sources (SHA-256 for files), update the central `manifest.json`, attach deliverables from this folder, and give absolute paths. State duration/resolution and embedded audio/caption status, and report remaining limitations. Keep editable working projects, timing inputs, drafts, silent intermediates, failed exports, and temporary renders with the project. Distinguish an installed skill, a preview and a completed export. Never reattach an older file as a rebuild.

## One folder for final MP4s

`~/Outputs/nile-outputs/` (`/home/kiki/Outputs/nile-outputs/`) is the single permanent folder for Nile's user-facing deliverables from every project and renderer, including EffectCraft. Store deliverables directly in this folder with descriptive, unique filenames; add a date or revision rather than replacing an existing file. Keep and update `manifest.json` here with the project source path, checksum and verification status. Project sources may be retained for reproducibility, but every file intended for delivery belongs in the central folder. Keep working projects, drafts, silent intermediates, failed exports and incomplete tests in project folders. Label any intentionally delivered technical demo clearly; a demo is not evidence of a completed production soundtrack.

## Audio completion gate

### Reference-led pacing and clean openings

**Full60-second correction:** For the revised Historical What-If6–10, the authoritative scoped contract is [full60-r2/WORKFLOW.md](historical-what-if-s01-20261203/full60-r2/WORKFLOW.md). Expand actual English story/narration to fill exactly60seconds at normal speed, with no padded scene gaps. Author dense new action and active reference-style information/prop/environment camera changes; do not shorten films to match thin scripts or rely only on actor tracking.


For the Historical What-If videos 6–10, apply the scoped [production contract](historical-what-if-s01-20261203/VIDEOS-06-10-WORKFLOW.md) before recording or building. The supplied local reference has been visually sampled across its entire 158.874-second runtime, with opening and camera-motion sequences reviewed separately. Offline automatic speech recognition measured approximately 155 words/minute overall; that is a pacing reference, not human listening approval or permission to clone the voice/content.

- Record at normal generation speed (1.0 for this batch) and retain the original audio timing. No time compression, tempo filters, varispeed, or automatic faster retries for speech. Use conversational phrasing and adjust action, pauses or film duration when the performance needs room.
- Schedule the film from actual spoken events. Remove the old automatic 320 ms start delay on every beat, 4.6-second beat minimum and 49.5-second film minimum. Begin audible opening speech promptly, overlap appropriate anticipation with speech, and make every longer pause an explicit visible story/reaction beat. Physical effects follow the actual contact, and subtitles follow the selected recording.
- Give each camera move an observable purpose, entry/landing composition, focal subject and contact clearance. Use the reference's varied detail-to-wide reveals, foreground parallax, lateral tracking, motivated pushes and held reactions. Do not copy its characters, script, shots or media, and do not substitute constant drifting/zooming for acting.
- Frame zero remains a live, striking thumbnail with a readable hook clear of faces and the hero prop. Continue the same animated take into the story. Hook/title exit first, supporting FICTIONAL WHAT-IF and place/incident labels follow, and all opening overlays are absent by 3.20 seconds. Thereafter only the subtitle overlay is permitted; labels cannot reappear after a scene transition or reverse seek. Physical writing on a story prop is scene content, not a replacement overlay.
- Before release, test native-frame opening motion, post-exit overlay absence, cue/sample identity at 1.0 speed, measured speech-to-picture/caption timing, contact-triggered effects, full decode, loudness/true peak and final MP4 visual samples. Record unavailable listening/continuous-playback checks honestly.

This contract supersedes only the old batch's timing and persistent-label conventions for the newly authorized episodes. Preserve the released episodes 1–5 and their checked sources; use isolated batch-2 files.

Every completed video must include balanced music, task-appropriate sound effects, requested narration or dialogue, and required transitions. Preserve speech intelligibility with level control and music ducking; stage and credit every asset. A silent video is incomplete when audio is part of the brief. Before delivery, verify non-silent audio, integrated loudness, true peak and audio/video duration alignment within one frame (document any intentional tail). Listen to and review the final mix when available; state any listening limitation instead of claiming it passed.

### Voice-over quality and free TTS

- **Installed local route:** read [KOKORO_VOICE_WORKFLOW.md](KOKORO_VOICE_WORKFLOW.md) for the actual text/G2P/model/voice/timing/encoding mechanism, manual loopback service, tested stock/blend options and limitations. Prefer this existing CPU installation for an appropriate synthetic audition before proposing another model download. Use `scripts/kokoro_narration.py` for request-hash take reuse and Nile-format word cues; it preserves raw timing and checks actual WAV duration. Keep unchanged takes and regenerate only changed lines. Reference tuning is disabled and is not exact cloning; no human reference has been used. Human listening and multilingual/long-load acceptance remain separate checks.
- **Recurring characters:** use the [versioned Kokoro character bank](voice-bank/kokoro-characters-v1/README.md) for explicit English stock auditions and reusable casting presets. The checked Kokoro runtime does not list Indonesian; do not label these samples Indonesian VO or personal clones, and do not overwrite an Indonesian brief with English narration. Casting and listening approval remain separate.
- If the user says a voice sounds robotic, do not reuse it unchanged. The current legacy projects use Microsoft Edge Neural voices through `edge-tts`; their narration scripts use Andrew/Guy/Aria, with rate boosts in the +7% to +8% range. Consider normal or slightly slower pacing, sentence/phrase pauses and more conversational copy before rejecting the voice itself.
- For truly zero per-generation cost and strongest natural acting, first consider a human-recorded performance (the user or a consenting speaker), edited with the existing local audio tools. No synthetic model reliably replaces a good performance.
- For synthetic, offline voice acting, audition Qwen3-TTS 1.7B: it supports natural-language style/emotion instructions and lists Apache-2.0 for the reviewed CustomVoice checkpoint, but is not installed or benchmarked on this host. Chatterbox is another local candidate: the 500M English model exposes exaggeration controls, Turbo is a smaller English model with paralinguistic tags, and Nano (110M) targets English CPU inference with tags. Upstream claims Nano can run 3× realtime on 8 CPU cores; that is not a benchmark for this PC. Check the exact model-card terms before use. This host has an Intel i7-1185G7, 16 GB RAM and Intel Iris Xe graphics; do not promise real-time or fast CPU inference. Keep any model environment and weights isolated from the core skillset, and obtain explicit consent for any reference voice used for cloning.
- Smaller local models can be easier to run but may offer less expressive control. Online no-cost neural voices (including Edge TTS) are convenient but rely on an external service, can change or become unavailable, and are not an unrestricted offline guarantee. Edge TTS allows rate, volume and pitch but its library does not permit arbitrary custom SSML style instructions. Avoid paid APIs or trials when the brief requires fully free generation.
- Before recording the full narration, audition a 10–20 second representative passage in contrasting delivery styles, listen for natural emphasis/pronunciation/pacing, and select only after review. Preserve take/audio timing; regenerate lines or adjust the script rather than applying heavy pitch/speed processing to force emotion. Then measure word/phrase timing and mix against music/SFX per this workflow.

## Existing verified local example

`gta6-3d-rebuild/` is the retained Three.js voxel example with narration timing and final-output checks. Inspect its current files before reusing anything; it is an example, not a generic template or source of authoritative GTA facts. Prior project exports stay unchanged during workflow configuration.

## Local animation toolkit

`cartoon-shorts-lab/README.md` is the setup/status index. Original source checkouts are retained under `cartoon-shorts-lab/sources/`; they are not allowed to replace the workflow or trigger their setup scripts automatically. The optional npm libraries are isolated to `cartoon-shorts-lab/animation-libraries/`. Existing Blender and FFmpeg are reused; portable Godot lives under `cartoon-shorts-lab/tools/godot/`; Rea-video and Manim/PyBullet use separate project-local Python environments under `cartoon-shorts-lab/envs/`. Reuse only after the relevant import or CLI check passes. A six-still Blender demo is evidence of that one renderer path, not a completed video pipeline. See the local lab manifest for known experimental packages, license flags and untested capabilities.

## Free media library

For projects that need music, sound effects, transitions or reaction accents, read `animator-free-media` and start with `~/OpenBot/Shared/media-library`. Use its manifest and README to select actual assets and check their individual license/provenance records. Prefer its original/generated material over copyrighted meme recordings. The collection is finite; a source registry entry is not an asset download or a universal license.

The user's preferred external source is **Pixabay** for suitable free music, background ambience and SFX. Start with already cleared cached Pixabay assets when they fit the scene; use original/library alternatives when they serve it better or rights are unresolved. Check each asset's licence, author/source, access date and Content ID status; preserve certificates when actually available. An embedded soundtrack is permitted only within the applicable terms. Do not include standalone Pixabay audio in source/delivery bundles or promise immunity from automated claims. See the [soundtrack route](creative-direction/README.md#soundtrack-direction-and-pixabay).

Stage selected assets into the project's `assets/library` with `media_assets.py stage ID --project PATH`. Keep `assets/ATTRIBUTION.json` and the per-asset license records with the editable project. Render from staged local files; do not modify shared assets or fetch from the network during export. Use the library's documented `mix` command or Python API for a music/SFX plan, preserve narration, and verify the final output's intelligibility, integrated loudness and true peak. Transition clips must be visibly composed into the scene timeline; an audio effect alone does not prove a visual transition.

The local check in `media-workflow-smoke/` demonstrates this integration on a short derivative of the existing narrated 3D video, leaving the original export intact. Read its verification report before treating that check as completed.

## Discovery and maintenance

- `python3 scripts/collect_animator_skills.py` previews missing workspace links.
- `python3 scripts/collect_animator_skills.py --apply` links relevant existing skills and regenerates the catalog. It preserves existing local variants and aborts on broken relevant source skills.
- Keep the global collection authoritative for newly linked skills. Local customized variants remain local; do not replace them merely because a similarly named global version exists.
- Check the actual entrypoint before treating a catalog name as production guidance. The generic `threejs` entry is an upstream pointer; the installed `threejs-scene-setup`, `threejs-animation` and other specialist entries contain the working instructions. Legacy `xingchi-*` aliases retain their source names; prefer a matching canonical folder when available, or read the resolved source directly.
- The installed OpenBot build scans only the first 200 names per workspace skill folder. Its app list is therefore incomplete for this collection. Use the full catalog and read the selected source files directly rather than assuming a missing app entry means a missing skill. Moving overflow into `.claude/skills` makes the app show provider warnings for this Codex setup and is not the configured solution. See [ANIMATOR_SKILLS_STATUS.md](ANIMATOR_SKILLS_STATUS.md) for verified counts and limits.
- New upstream releases require deliberate review and installation. Refreshing this catalog does not update third-party code, dependencies, accounts or paid services.

# Animation styles and selection guide

This is Nile's style-selection part of ANIMATOR_WORKFLOW.md, routed through the installed motion-animation-style skill. Checked November 25, 2026.

The catalog has **117 entries**: 16 installed visual recipes, 39 template styles, 33 narrative/visual guides, 21 gallery looks, 3 additional named references and 5 service-dependent template references. These are source entries, not 117 distinct aesthetics or tested renderers: paper, blueprint, pixel and stick-figure variants overlap. It covers the explicitly enumerated local collections below, not every possible animation style. Machine-readable paths, status and source hashes: animation-styles.json.

## Lemo-Opuscar extension — November 28, 2026

An additional **99 pinned source styles** are available through lemo-opuscar, with the complete style catalog and machine-readable index. These overlap the earlier 117 entries and are not 99 certified renderers or a deduplicated combined aesthetic count. Use LEMO_OPUSCAR.md for local runtime, licensing and workflow precedence.

## Choose and set up a style

The additional Stickman Video Director extension supplies 17 upstream style IDs across Model Engine A1–A9 and Code Engine B1–B8, with bundled reference charts and sample media. Consult its installed style picker when relevant. These IDs overlap existing looks and are kept separate from the earlier 117-entry count; installation is not renderer, service or sample-equivalence certification.

1. Use the user's requested look. Read its relevant installed skill and inspect only the source references needed for ideas. The shared repositories remain reference material; their setup, approval, account and production instructions do not replace this workflow.
2. If no look is given, choose one that explains the subject clearly and state the choice briefly. Reserve questions for a material ambiguity. Use the routing table below; do not combine every style just because it is listed.
3. Write the project's style contract before building: selected entry ID and source; actual 2D/3D technique and renderer; palette in hex; fonts and type sizes; silhouettes, outline/material/texture rules; motion timing/easing; camera language; transitions; narration/caption treatment; aspect ratio, FPS and safe areas. Follow explicit mixed-style requests with a scene-by-scene contract and shared typography, palette and timing.
4. Inspect the existing renderer and make a representative rendered proof shot plus a short motion preview. A name or reference image cannot establish implementation readiness. Real 3D requires geometry, perspective/depth and actual camera/object motion. Paper layers with parallax are 2.5D; call them that. Subtitle overlays may stay flat.
5. Keep the style coherent through the timeline and verify it in the final-file frames. Measure narration and subtitle timing, stage licensed audio, and complete the existing MP4 checks in the production workflow.

For references, read source text and drawing code selectively. Do not execute repository scripts or install their dependencies merely to list or choose a style. Existing user authorization and tool rules govern any later implementation. The pinned repository catalog is VIDEO_REFERENCE_LIBRARY.md; its 404 and source caveats still apply.

## Route by visual goal

| Visual goal | Starting choices | Implementation and proof |
| --- | --- | --- |
| A dimensional world, character or action story | Voxel, low-poly, 3D cartoon, brick toy, clay | Actual meshes and animation; verify perspective, lighting, camera and object motion |
| A device or product explanation | Exploded breakdown, glass product, brand-driven reveal | Mesh parts, readable materials, unclipped labels and useful camera movement |
| A factual journey or quantity | Map route, graph, math diagram, data-story, transit map | Check geography/data labels, scales and narration correspondence |
| A drawn story | Whiteboard, chalkboard, pencil, ink, crayon, watercolour, stick figure | SVG/Canvas or a suitable 2D renderer; preserve line/texture and motion character |
| A tactile documentary or history | Cut-paper, Vox-style collage, scrapbook, newsreel | Layered compositing; record source rights and distinguish parallax from full 3D |
| A software or brand launch | Clean demo, continuous journey, UI morph, Swiss type, high-energy promo | Reconstructed UI or licensed media; readable actions, type and restrained transitions |
| Abstract or scientific motion | Liquid, generative field, microscope, lidar, hologram | Explain the visual meaning and verify deterministic motion and legibility |

## Installed visual recipes — 16

These entrypoints already exist in the workspace. They are guidance, not runtime or provider certifications. `zach-3d-films` is an alias of `zach-d-films`, not another aesthetic. `motion-graphics`, `motion-video-director` and `motion-animation-style` are production/style routers rather than additional styles.

| Recipe | Look / best use | Installed entrypoint |
| --- | --- | --- |
| Minimal black-and-white line art | Thin outlines, a moving dot, quiet typography; calm conceptual stories. | [minimalistic-graphics](./.agents/skills/minimalistic-graphics/SKILL.md) |
| Branching monochrome line art (Dan Koe reference) | A growing hairline tree, restrained pulses; choices, habits and compounding. | [dan-koe](./.agents/skills/dan-koe/SKILL.md) |
| Flat-vector science (Kurzgesagt reference) | Rounded vivid shapes and clear labels; illustrated science and space. | [kurzgesagt](./.agents/skills/kurzgesagt/SKILL.md) |
| Minecraft / voxel 3D | Block geometry, pixel textures, block-by-block building and camera travel. | [minecraft](./.agents/skills/minecraft/SKILL.md) |
| PS1 / N64 retro low-poly 3D | Faceted meshes, pixelation, dithering and deliberately limited detail. | [low-poly](./.agents/skills/low-poly/SKILL.md) |
| 3D cartoon explainer (Zach / Zack D. Films reference) | Procedural characters and props, slow-motion action and visible depth. | [zach-d-films](./.agents/skills/zach-d-films/SKILL.md) |
| Stick-figure cartoon explainer | Outlined characters, expressive poses, playful worlds and action beats. | [stick-figure](./.agents/skills/stick-figure/SKILL.md) |
| Exploded product breakdown | Separated 3D parts, leader lines and labels for internal structure. | [breakdown](./.agents/skills/breakdown/SKILL.md) |
| 3D map route / journey | A route draws through a dimensional city while a camera follows. | [map-route](./.agents/skills/map-route/SKILL.md) |
| Minimal animated graph / statistic | A line draws while a counter follows; use verified data and clear scales. | [graph](./.agents/skills/graph/SKILL.md) |
| Clean product / SaaS explainer | Airy UI, clear text, close product demonstrations and restrained moves. | [explainer-default](./.agents/skills/explainer-default/SKILL.md) |
| Continuous-shot journey explainer | One hero object travels through stations; camera follows and reveals the whole. | [explainer-engaging](./.agents/skills/explainer-engaging/SKILL.md) |
| High-energy kinetic promo | Beat-aligned cuts, kinetic type, carrying shapes and strong accents. | [explainer-high-energy](./.agents/skills/explainer-high-energy/SKILL.md) |
| Continuous one-shape motion B-roll | A morphing element supports the speaker, timed to actual transcript words. | [motion-broll](./.agents/skills/motion-broll/SKILL.md) |
| Minimal vector logo reveal | Clean SVG contours with draw-on, reveal and deliberate logo choreography. | [pixel2motion](./.agents/skills/pixel2motion/SKILL.md) |
| Brand-driven motion system | Use supplied brand palette, typography, shapes and motion rules consistently. | [brandkit](./.agents/skills/brandkit/SKILL.md) |

## Template styles — all 39

From the pinned deenukhan/animation-styles reference snapshot, revision `7f7afbd4c5a216135e51be354cb245dcfabedb3a`. Entrypoint and registration catalog. The examples use one five-second silent story; that story, duration, format and silence are not defaults for user projects. The five “3D look” references describe mesh/software rendering; their production readiness remains unverified here.

### Drawn on a board

| ID / style | Visual treatment | Drawing source |
| --- | --- | --- |
| `01-whiteboard` — Whiteboard | A marker hand draws black lines on a white board, then fills the cup with colour. | originals.tsx |
| `02-chalkboard` — Chalkboard | Dusty coloured chalk on a green-black board in a wooden frame. | boards.tsx |
| `05-notepad-doodle` — Notepad doodle | Blue and red ballpoint doodles on lined, spiral-bound notebook paper. | boards.tsx |
| `06-blueprint` — Blueprint | White technical drawing on blueprint blue, with grid, dimensions and a title block. | boards.tsx |

### Hand-drawn and painted

| ID / style | Visual treatment | Drawing source |
| --- | --- | --- |
| `08-hand-drawn` — Hand-drawn pencil sketch | Wobbly graphite lines and soft shading on warm paper, drawn on twos. | originals.tsx |
| `09-urban-sketch` — Urban sketch | Loose ink lines with watercolour washes and a street in the background. | paint.tsx |
| `10-crayon-book` — Crayon book | Waxy crayon strokes like a child's colouring book, with a sun and crayons. | paint.tsx |
| `11-watercolour` — Watercolour | Soft wet-edged washes and blooms on textured paper. | paint.tsx |
| `13-one-line` — One line | A single unbroken white line draws everything on a bold flat colour. | line.tsx |
| `16-cel-line-boil` — Cel line boil | Classic frame-by-frame cel look: ink outlines that jitter (boil) every few frames. | line.tsx |

### Cartoon

| ID / style | Visual treatment | Drawing source |
| --- | --- | --- |
| `17-flat-vector` — Flat vector | Clean 2D flat shapes, bright colours and no outlines, like an explainer app. | toon.tsx |
| `21-cel-anime-80s` — 80s cel anime | Hard cel shading, a sunset sky and a city skyline, like an 80s anime still. | toon.tsx |
| `22-stick-figure` — Stick figure | A white round-head stick figure pours the chai under one hanging lamp. | toon.tsx |

### Paper and puppets

| ID / style | Visual treatment | Drawing source |
| --- | --- | --- |
| `23-cut-out` — Cut-out collage | Paper shapes with torn edges and drop shadows, moved like a cut-out puppet. | originals.tsx |
| `24-red-papercut` — Red papercut | Red cut paper with lacy patterns and flowers on a warm background. | paper.tsx |
| `25-paper-pop-up` — Paper pop-up | A pop-up book page: layered card that stands up with folds and shadows. | paper.tsx |
| `27-shadow-puppet` — Shadow puppet | Black puppets with cut-out holes on rods, lit from behind on a glowing screen. | paper.tsx |

### Print and craft

| ID / style | Visual treatment | Drawing source |
| --- | --- | --- |
| `28-woodcut` — Woodcut | Black and white relief print with gouged lines and rough edges. | print.tsx |
| `29-engraving` — Engraving | Fine hatched lines like an old banknote, in a green ornamental frame. | print.tsx |
| `31-silkscreen-poster` — Silkscreen poster | Flat ink layers, sunburst rays and slight misregistration, like a screen-printed poster. | print.tsx |
| `33-ukiyo-e` — Ukiyo-e | Flat colour and ink outlines like a Japanese woodblock print, with clouds and blossom. | craft.tsx |
| `34-art-deco` — Art deco | Gold lines, stepped frames and sunrays on deep teal, like a 1920s poster. | craft.tsx |
| `35-stained-glass` — Stained glass | Coloured glass panes and black lead lines in an arched window. | craft.tsx |

### Graphic and explainer

| ID / style | Visual treatment | Drawing source |
| --- | --- | --- |
| `39-memphis-diorama` — Memphis diorama | 80s Memphis design: loud patterns, squiggles and a checkered floor in a little room. | graphic-and-cinema.tsx |
| `51-sticker-explainer` — Sticker explainer | Die-cut stickers with white borders that pop in, with bold word stickers. | info.tsx |
| `52-math-diagram` — Math diagram | A chalk-on-navy maths explainer: angles, points, a dotted pour path and a fill graph. | info.tsx |

### 3D look

| ID / style | Visual treatment | Drawing source |
| --- | --- | --- |
| `57-low-poly-island` — Low-poly island | Faceted low-poly 3D: the cup sits on a tiny island with palm trees in a polygon sea. | island-and-bricks.ts |
| `58-brick-toy` — Brick toy | Everything built from toy bricks and studs on a green baseplate. | island-and-bricks.ts |
| `59-glass-product` — Glass product | A clear glass kettle and cup lit like a product shot, with refraction and glow. | glass.ts |
| `62-claymation` — Claymation | Lumpy plasticine shapes with fingerprints, stepped like stop-motion. | clay-and-lidar.ts |
| `80-lidar-survey` — Lidar survey | A glowing 3D point cloud, like a laser scan, in blue and gold. | clay-and-lidar.ts |

### Cinema eras

| ID / style | Visual treatment | Drawing source |
| --- | --- | --- |
| `70-silent-film` — Silent film | Black and white 1920s film: grain, flicker, scratches and a stage curtain. | graphic-and-cinema.tsx |
| `71-newsreel` — Newsreel | Sepia 1940s newsreel with a slanted headline banner and film damage. | graphic-and-cinema.tsx |

### Screens and science

| ID / style | Visual treatment | Drawing source |
| --- | --- | --- |
| `64-pixel-art-rpg` — Pixel art RPG | Chunky pixel sprites and stepped motion in a cosy room, with a game dialogue box. | pixel.tsx |
| `81-microscope` — Microscope | The chai seen through a microscope: a round lens view of bubbles and specks. | microscope.tsx |
| `84-hologram-hud` — Hologram HUD | A cyan sci-fi hologram with wireframes, readouts and a fill gauge. | hologram.tsx |
| `85-circuit-board` — Circuit board | A green circuit board where the chai flows along glowing copper traces. | circuit.tsx |

### Abstract

| ID / style | Visual treatment | Drawing source |
| --- | --- | --- |
| `87-liquid-motion` — Liquid motion | Smooth, bouncy, glossy shapes that stretch and settle like liquid. | abstract.tsx |
| `89-generative-abstract` — Generative abstract | Thousands of tiny strokes in a flow field that form the kettle, pour and cup. | abstract.tsx |

## Narrative and visual style guides — all 33

These combine aesthetics with presentation formats. “Free” means an open visual choice, not a fixed look. The brand guide includes Apple, Samsung, Ferrari, Nike and Spotify reference presets plus supplied DESIGN.md; they are references for design traits, not affiliations or bundled brand assets.

| ID | Guide / format | Source |
| --- | --- | --- |
| `arcade` | 16-bit arcade | guide |
| `beat` | beat-synced footage | guide |
| `blueprint` | blueprint | guide |
| `brand` | brand design language (Apple, Samsung, Ferrari, Nike, Spotify presets, or any site's DESIGN.md) | guide |
| `collage` | torn-paper collage | guide |
| `comic` | hero comic | guide |
| `comicbook` | comic book issue (cover, page turns, splash pages) | guide |
| `detective` | detective evidence board | guide |
| `documentary` | documentary case file | guide |
| `free` | free | guide |
| `handdrawn` | hand-drawn + 8-bit minis (default) | guide |
| `infomercial` | home-shopping infomercial | guide |
| `lyric` | lyric music video | guide |
| `manual` | assembly manual | guide |
| `mathlecture` | math proof lecture | guide |
| `motion` | brand motion graphics | guide |
| `museum` | museum exhibit tour | guide |
| `neon` | neon sign | guide |
| `news` | breaking-news broadcast | guide |
| `particles` | particles | guide |
| `rpg` | 16-bit RPG quest | guide |
| `sand` | sand art chronicle | guide |
| `scrapbook` | scrapbook | guide |
| `splitflap` | split-flap board | guide |
| `sports` | sports broadcast | guide |
| `storybook` | picture storybook | guide |
| `terminal` | CRT terminal | guide |
| `thermal` | thermal receipt | guide |
| `trailer` | movie trailer | guide |
| `transit` | transit map | guide |
| `uimorph` | UI morph | guide |
| `weather` | TV weather forecast | guide |
| `whiteboard` | whiteboard lecture | guide |

## Gallery looks — all 21

From the pinned claude-video-2 reference gallery. Several titles name the demonstration story or UI format rather than a distinct medium. Listed media availability is not a verified local render.

| ID / look | Suggested subject from source | Source |
| --- | --- | --- |
| `paper-world` — Cut-paper world | Story openers, travel, calm brand films | style guide |
| `ink-line` — One ink line | Brand stings, calm intros, one idea into the next | style guide |
| `weather-widget` — One widget, every sky | App and product UI promos, change over time | style guide |
| `data-story` — Where viewers leave | Charts, data stories, before and after | style guide |
| `swiss-kinetic` — Swiss kinetic type | Kinetic type, music, bold titles | style guide |
| `particle-field` — Ten thousand points | AI and science topics, reveals, portraits | style guide |
| `growing-city` — A city that grows | Growth stories, milestones, worlds that build | style guide |
| `explainer-diagram` — How an AI makes a video | Workflows, how it works, tool explainers | style guide |
| `time-travel` — 30,000 years in 15 seconds | History, timelines, then and now | style guide |
| `editor-ui` — Edited in a pro editor | AI edits my video, intros, before and after | style guide |
| `motion-app-ui` — Animated in a motion app | Easing and keyframe explainers, title launches | style guide |
| `design-app-ui` — A thumbnail, designed | Design tool demos, thumbnails, layout builds | style guide |
| `audio-app-ui` — Scored in a music app | Music and audio demos, beat sync | style guide |
| `swiss-grid` — Swiss grid | Titles, product facts, launch cards | style guide |
| `editorial-paper` — Editorial paper | Data, charts, what the numbers say | style guide |
| `midnight-grid` — Midnight grid | Tech explainers, diagrams, flows | style guide |
| `paper-cut` — Paper cut | Title cards, gentle brand moments, loops | style guide |
| `risograph` — Risograph | Events, music, playful promos | style guide |
| `blueprint` — Blueprint | How things work, product parts | style guide |
| `graphite-ui` — Graphite UI | Software launches, feature reveals | style guide |
| `poster-pop` — Poster pop | Hooks, Shorts, countdowns, big claims | style guide |

## Additional named references — 3

| Look | Visual treatment | Source |
| --- | --- | --- |
| Living ink / line-art scenes | Thin ink illustrations with character walks, environmental action and day/night changes. | reference |
| Documentary halftone paper collage (Vox reference) | Halftone photo cut-outs, scissor borders, torn paper and stepped movement. | reference |
| Paper-style talking-head edit | A camera card, textured paper boards, counters and word-timed captions. | reference |

## Service-dependent template references — 5

The HyperFrames source lists these Pro templates; their template contents were not fetched and no service was activated. They are reference names only. A future request must establish availability, cost and authorization before any service use.

| Template ID | Source label | Listing |
| --- | --- | --- |
| `collage-explainer` | Collage Explainer | source listing |
| `finance-explainer` | Finance Explainer | source listing |
| `animated-science-explainer` | Animated Science Explainer | source listing |
| `3d-brand-explainer` | 3D Brand Explainer | source listing |
| `3d-true-crime` | 3D True Crime | source listing |

## Motion vocabulary to pair with a style

These are techniques, not additional catalog aesthetics. Pick only what serves the shot. Source: motion-video-director sections 5–7, choreograph, animation-principles and morphing-icons. Interactive-UI timing rules apply to UI; they do not impose a universal length on film shots.

| Layer | Available vocabulary |
| --- | --- |
| Timing and character | Smooth eased motion, spring/overshoot, anticipation, squash/stretch, arcs, follow-through/overlap, secondary action, stagger, stepped-on-twos/threes, deliberate holds, loopable action |
| Typography | Word pop, karaoke highlight, kinetic type, typewriter, mask reveal, split/scramble type, script/bold pairing, extruded 3D type, orbiting ring text, text behind a subject using a matte |
| Shape / UI | Morph, draw-on, counters, chart traces, progress bars, cursor/selection handles, toggle, notification/chat cards, icon animation |
| Camera / dimensional staging | Orbit, dolly/push-in, fly-through, depth parallax, object turntable, floating cards, exploded parts, camera-follow journey |
| Materials / surface | Halftone, monochrome plus accent, duotone, torn paper, ink/brush, grain, scanline, bokeh, light leak, neon, film burn |
| Objects / accents | Sticker peel/curl, polaroid, tape, arrows, emoji, confetti, particles, rigged 2D characters, Lottie icons/characters |
| Transitions / edit | Match cut, hard cut, crossfade, wipe/mask, torn-paper/ink wipe, whip-pan, zoom-through, speed ramp, freeze-frame label, split screen, impact shake, RGB/glitch accent |

Use flashes, shake, glitch, particle bursts and neon only when the selected look and audience justify them. Keep one focal point, clear eye-trace, meaningful staging and readable captions. Do not turn techniques into a requirement to use all effects.

## Readiness and maintenance

This setup changed documents and a local catalog only. No new style was rendered, no shared source/skill was edited, and no runtime, account, service or model was installed or activated. Only the retained GTA voxel example has its previously recorded project-specific final-video evidence; it is not a certification of every listed 3D style.

To refresh: inspect the selected local source catalogs without executing upstream scripts, retain stable entry IDs and aliases, update this guide and animation-styles.json together, validate every source link/hash, and re-check the workflow summary counts. Review new source snapshots deliberately. Keep external reference material subordinate to the user's request and the existing production workflow.

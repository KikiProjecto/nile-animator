# Animation styles and selection guide

This is Nile's style-selection part of [ANIMATOR_WORKFLOW.md](ANIMATOR_WORKFLOW.md), routed through the installed [motion-animation-style](.agents/skills/motion-animation-style/SKILL.md) skill. Checked November 25, 2026.

The catalog has **117 entries**: 16 installed visual recipes, 39 template styles, 33 narrative/visual guides, 21 gallery looks, 3 additional named references and 5 service-dependent template references. These are source entries, not 117 distinct aesthetics or tested renderers: paper, blueprint, pixel and stick-figure variants overlap. It covers the explicitly enumerated local collections below, not every possible animation style. Machine-readable paths, status and source hashes: [animation-styles.json](animation-styles.json).

## Lemo-Opuscar extension — November 28, 2026

An additional **99 pinned source styles** are available through [lemo-opuscar](.agents/skills/lemo-opuscar/SKILL.md), with the complete [style catalog](tools/lemo-opuscar/STYLE_CATALOG.md) and [machine-readable index](tools/lemo-opuscar/styles.json). These overlap the earlier 117 entries and are not 99 certified renderers or a deduplicated combined aesthetic count. Use [LEMO_OPUSCAR.md](LEMO_OPUSCAR.md) for local runtime, licensing and workflow precedence.

## Choose and set up a style

The additional [Stickman Video Director extension](STICKMAN_VIDEO_DIRECTOR.md) supplies 17 upstream style IDs across Model Engine A1–A9 and Code Engine B1–B8, with bundled reference charts and sample media. Consult its [installed style picker](.agents/skills/directing-stickman-videos/references/style-selection.md) when relevant. These IDs overlap existing looks and are kept separate from the earlier 117-entry count; installation is not renderer, service or sample-equivalence certification.

1. Use the user's requested look. Read its relevant installed skill and inspect only the source references needed for ideas. The shared repositories remain reference material; their setup, approval, account and production instructions do not replace this workflow.
2. If no look is given, choose one that explains the subject clearly and state the choice briefly. Reserve questions for a material ambiguity. Use the routing table below; do not combine every style just because it is listed.
3. Write the project's style contract before building: selected entry ID and source; actual 2D/3D technique and renderer; palette in hex; fonts and type sizes; silhouettes, outline/material/texture rules; motion timing/easing; camera language; transitions; narration/caption treatment; aspect ratio, FPS and safe areas. Follow explicit mixed-style requests with a scene-by-scene contract and shared typography, palette and timing.
4. Inspect the existing renderer and make a representative rendered proof shot plus a short motion preview. A name or reference image cannot establish implementation readiness. Real 3D requires geometry, perspective/depth and actual camera/object motion. Paper layers with parallax are 2.5D; call them that. Subtitle overlays may stay flat.
5. Keep the style coherent through the timeline and verify it in the final-file frames. Measure narration and subtitle timing, stage licensed audio, and complete the existing MP4 checks in the production workflow.

For references, read source text and drawing code selectively. Do not execute repository scripts or install their dependencies merely to list or choose a style. Existing user authorization and tool rules govern any later implementation. The pinned repository catalog is [VIDEO_REFERENCE_LIBRARY.md](VIDEO_REFERENCE_LIBRARY.md); its 404 and source caveats still apply.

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
| Minimal black-and-white line art | Thin outlines, a moving dot, quiet typography; calm conceptual stories. | [minimalistic-graphics](</home/kiki/OpenBot/Agents/agent-8d7d073d-b718-4c28-bc8c-3819e3194d51/.agents/skills/minimalistic-graphics/SKILL.md>) |
| Branching monochrome line art (Dan Koe reference) | A growing hairline tree, restrained pulses; choices, habits and compounding. | [dan-koe](</home/kiki/OpenBot/Agents/agent-8d7d073d-b718-4c28-bc8c-3819e3194d51/.agents/skills/dan-koe/SKILL.md>) |
| Flat-vector science (Kurzgesagt reference) | Rounded vivid shapes and clear labels; illustrated science and space. | [kurzgesagt](</home/kiki/OpenBot/Agents/agent-8d7d073d-b718-4c28-bc8c-3819e3194d51/.agents/skills/kurzgesagt/SKILL.md>) |
| Minecraft / voxel 3D | Block geometry, pixel textures, block-by-block building and camera travel. | [minecraft](</home/kiki/OpenBot/Agents/agent-8d7d073d-b718-4c28-bc8c-3819e3194d51/.agents/skills/minecraft/SKILL.md>) |
| PS1 / N64 retro low-poly 3D | Faceted meshes, pixelation, dithering and deliberately limited detail. | [low-poly](</home/kiki/OpenBot/Agents/agent-8d7d073d-b718-4c28-bc8c-3819e3194d51/.agents/skills/low-poly/SKILL.md>) |
| 3D cartoon explainer (Zach / Zack D. Films reference) | Procedural characters and props, slow-motion action and visible depth. | [zach-d-films](</home/kiki/OpenBot/Agents/agent-8d7d073d-b718-4c28-bc8c-3819e3194d51/.agents/skills/zach-d-films/SKILL.md>) |
| Stick-figure cartoon explainer | Outlined characters, expressive poses, playful worlds and action beats. | [stick-figure](</home/kiki/OpenBot/Agents/agent-8d7d073d-b718-4c28-bc8c-3819e3194d51/.agents/skills/stick-figure/SKILL.md>) |
| Exploded product breakdown | Separated 3D parts, leader lines and labels for internal structure. | [breakdown](</home/kiki/OpenBot/Agents/agent-8d7d073d-b718-4c28-bc8c-3819e3194d51/.agents/skills/breakdown/SKILL.md>) |
| 3D map route / journey | A route draws through a dimensional city while a camera follows. | [map-route](</home/kiki/OpenBot/Agents/agent-8d7d073d-b718-4c28-bc8c-3819e3194d51/.agents/skills/map-route/SKILL.md>) |
| Minimal animated graph / statistic | A line draws while a counter follows; use verified data and clear scales. | [graph](</home/kiki/OpenBot/Agents/agent-8d7d073d-b718-4c28-bc8c-3819e3194d51/.agents/skills/graph/SKILL.md>) |
| Clean product / SaaS explainer | Airy UI, clear text, close product demonstrations and restrained moves. | [explainer-default](</home/kiki/OpenBot/Agents/agent-8d7d073d-b718-4c28-bc8c-3819e3194d51/.agents/skills/explainer-default/SKILL.md>) |
| Continuous-shot journey explainer | One hero object travels through stations; camera follows and reveals the whole. | [explainer-engaging](</home/kiki/OpenBot/Agents/agent-8d7d073d-b718-4c28-bc8c-3819e3194d51/.agents/skills/explainer-engaging/SKILL.md>) |
| High-energy kinetic promo | Beat-aligned cuts, kinetic type, carrying shapes and strong accents. | [explainer-high-energy](</home/kiki/OpenBot/Agents/agent-8d7d073d-b718-4c28-bc8c-3819e3194d51/.agents/skills/explainer-high-energy/SKILL.md>) |
| Continuous one-shape motion B-roll | A morphing element supports the speaker, timed to actual transcript words. | [motion-broll](</home/kiki/OpenBot/Agents/agent-8d7d073d-b718-4c28-bc8c-3819e3194d51/.agents/skills/motion-broll/SKILL.md>) |
| Minimal vector logo reveal | Clean SVG contours with draw-on, reveal and deliberate logo choreography. | [pixel2motion](</home/kiki/OpenBot/Agents/agent-8d7d073d-b718-4c28-bc8c-3819e3194d51/.agents/skills/pixel2motion/SKILL.md>) |
| Brand-driven motion system | Use supplied brand palette, typography, shapes and motion rules consistently. | [brandkit](</home/kiki/OpenBot/Agents/agent-8d7d073d-b718-4c28-bc8c-3819e3194d51/.agents/skills/brandkit/SKILL.md>) |

## Template styles — all 39

From the pinned deenukhan/animation-styles reference snapshot, revision `7f7afbd4c5a216135e51be354cb245dcfabedb3a`. [Entrypoint](</home/kiki/OpenBot/Shared/animation-skill-management/sources/deenukhan--animation-styles--sparse/SKILL.md>) and [registration catalog](</home/kiki/OpenBot/Shared/animation-skill-management/sources/deenukhan--animation-styles--sparse/src/catalog.ts>). The examples use one five-second silent story; that story, duration, format and silence are not defaults for user projects. The five “3D look” references describe mesh/software rendering; their production readiness remains unverified here.

### Drawn on a board

| ID / style | Visual treatment | Drawing source |
| --- | --- | --- |
| `01-whiteboard` — Whiteboard | A marker hand draws black lines on a white board, then fills the cup with colour. | [originals.tsx](</home/kiki/OpenBot/Shared/animation-skill-management/sources/deenukhan--animation-styles--sparse/src/styles/originals/originals.tsx>) |
| `02-chalkboard` — Chalkboard | Dusty coloured chalk on a green-black board in a wooden frame. | [boards.tsx](</home/kiki/OpenBot/Shared/animation-skill-management/sources/deenukhan--animation-styles--sparse/src/styles/drawn/boards.tsx>) |
| `05-notepad-doodle` — Notepad doodle | Blue and red ballpoint doodles on lined, spiral-bound notebook paper. | [boards.tsx](</home/kiki/OpenBot/Shared/animation-skill-management/sources/deenukhan--animation-styles--sparse/src/styles/drawn/boards.tsx>) |
| `06-blueprint` — Blueprint | White technical drawing on blueprint blue, with grid, dimensions and a title block. | [boards.tsx](</home/kiki/OpenBot/Shared/animation-skill-management/sources/deenukhan--animation-styles--sparse/src/styles/drawn/boards.tsx>) |

### Hand-drawn and painted

| ID / style | Visual treatment | Drawing source |
| --- | --- | --- |
| `08-hand-drawn` — Hand-drawn pencil sketch | Wobbly graphite lines and soft shading on warm paper, drawn on twos. | [originals.tsx](</home/kiki/OpenBot/Shared/animation-skill-management/sources/deenukhan--animation-styles--sparse/src/styles/originals/originals.tsx>) |
| `09-urban-sketch` — Urban sketch | Loose ink lines with watercolour washes and a street in the background. | [paint.tsx](</home/kiki/OpenBot/Shared/animation-skill-management/sources/deenukhan--animation-styles--sparse/src/styles/drawn/paint.tsx>) |
| `10-crayon-book` — Crayon book | Waxy crayon strokes like a child's colouring book, with a sun and crayons. | [paint.tsx](</home/kiki/OpenBot/Shared/animation-skill-management/sources/deenukhan--animation-styles--sparse/src/styles/drawn/paint.tsx>) |
| `11-watercolour` — Watercolour | Soft wet-edged washes and blooms on textured paper. | [paint.tsx](</home/kiki/OpenBot/Shared/animation-skill-management/sources/deenukhan--animation-styles--sparse/src/styles/drawn/paint.tsx>) |
| `13-one-line` — One line | A single unbroken white line draws everything on a bold flat colour. | [line.tsx](</home/kiki/OpenBot/Shared/animation-skill-management/sources/deenukhan--animation-styles--sparse/src/styles/drawn/line.tsx>) |
| `16-cel-line-boil` — Cel line boil | Classic frame-by-frame cel look: ink outlines that jitter (boil) every few frames. | [line.tsx](</home/kiki/OpenBot/Shared/animation-skill-management/sources/deenukhan--animation-styles--sparse/src/styles/drawn/line.tsx>) |

### Cartoon

| ID / style | Visual treatment | Drawing source |
| --- | --- | --- |
| `17-flat-vector` — Flat vector | Clean 2D flat shapes, bright colours and no outlines, like an explainer app. | [toon.tsx](</home/kiki/OpenBot/Shared/animation-skill-management/sources/deenukhan--animation-styles--sparse/src/styles/toon-and-paper/toon.tsx>) |
| `21-cel-anime-80s` — 80s cel anime | Hard cel shading, a sunset sky and a city skyline, like an 80s anime still. | [toon.tsx](</home/kiki/OpenBot/Shared/animation-skill-management/sources/deenukhan--animation-styles--sparse/src/styles/toon-and-paper/toon.tsx>) |
| `22-stick-figure` — Stick figure | A white round-head stick figure pours the chai under one hanging lamp. | [toon.tsx](</home/kiki/OpenBot/Shared/animation-skill-management/sources/deenukhan--animation-styles--sparse/src/styles/toon-and-paper/toon.tsx>) |

### Paper and puppets

| ID / style | Visual treatment | Drawing source |
| --- | --- | --- |
| `23-cut-out` — Cut-out collage | Paper shapes with torn edges and drop shadows, moved like a cut-out puppet. | [originals.tsx](</home/kiki/OpenBot/Shared/animation-skill-management/sources/deenukhan--animation-styles--sparse/src/styles/originals/originals.tsx>) |
| `24-red-papercut` — Red papercut | Red cut paper with lacy patterns and flowers on a warm background. | [paper.tsx](</home/kiki/OpenBot/Shared/animation-skill-management/sources/deenukhan--animation-styles--sparse/src/styles/toon-and-paper/paper.tsx>) |
| `25-paper-pop-up` — Paper pop-up | A pop-up book page: layered card that stands up with folds and shadows. | [paper.tsx](</home/kiki/OpenBot/Shared/animation-skill-management/sources/deenukhan--animation-styles--sparse/src/styles/toon-and-paper/paper.tsx>) |
| `27-shadow-puppet` — Shadow puppet | Black puppets with cut-out holes on rods, lit from behind on a glowing screen. | [paper.tsx](</home/kiki/OpenBot/Shared/animation-skill-management/sources/deenukhan--animation-styles--sparse/src/styles/toon-and-paper/paper.tsx>) |

### Print and craft

| ID / style | Visual treatment | Drawing source |
| --- | --- | --- |
| `28-woodcut` — Woodcut | Black and white relief print with gouged lines and rough edges. | [print.tsx](</home/kiki/OpenBot/Shared/animation-skill-management/sources/deenukhan--animation-styles--sparse/src/styles/print-and-abstract/print.tsx>) |
| `29-engraving` — Engraving | Fine hatched lines like an old banknote, in a green ornamental frame. | [print.tsx](</home/kiki/OpenBot/Shared/animation-skill-management/sources/deenukhan--animation-styles--sparse/src/styles/print-and-abstract/print.tsx>) |
| `31-silkscreen-poster` — Silkscreen poster | Flat ink layers, sunburst rays and slight misregistration, like a screen-printed poster. | [print.tsx](</home/kiki/OpenBot/Shared/animation-skill-management/sources/deenukhan--animation-styles--sparse/src/styles/print-and-abstract/print.tsx>) |
| `33-ukiyo-e` — Ukiyo-e | Flat colour and ink outlines like a Japanese woodblock print, with clouds and blossom. | [craft.tsx](</home/kiki/OpenBot/Shared/animation-skill-management/sources/deenukhan--animation-styles--sparse/src/styles/print-and-abstract/craft.tsx>) |
| `34-art-deco` — Art deco | Gold lines, stepped frames and sunrays on deep teal, like a 1920s poster. | [craft.tsx](</home/kiki/OpenBot/Shared/animation-skill-management/sources/deenukhan--animation-styles--sparse/src/styles/print-and-abstract/craft.tsx>) |
| `35-stained-glass` — Stained glass | Coloured glass panes and black lead lines in an arched window. | [craft.tsx](</home/kiki/OpenBot/Shared/animation-skill-management/sources/deenukhan--animation-styles--sparse/src/styles/print-and-abstract/craft.tsx>) |

### Graphic and explainer

| ID / style | Visual treatment | Drawing source |
| --- | --- | --- |
| `39-memphis-diorama` — Memphis diorama | 80s Memphis design: loud patterns, squiggles and a checkered floor in a little room. | [graphic-and-cinema.tsx](</home/kiki/OpenBot/Shared/animation-skill-management/sources/deenukhan--animation-styles--sparse/src/styles/graphic-and-cinema/graphic-and-cinema.tsx>) |
| `51-sticker-explainer` — Sticker explainer | Die-cut stickers with white borders that pop in, with bold word stickers. | [info.tsx](</home/kiki/OpenBot/Shared/animation-skill-management/sources/deenukhan--animation-styles--sparse/src/styles/info/info.tsx>) |
| `52-math-diagram` — Math diagram | A chalk-on-navy maths explainer: angles, points, a dotted pour path and a fill graph. | [info.tsx](</home/kiki/OpenBot/Shared/animation-skill-management/sources/deenukhan--animation-styles--sparse/src/styles/info/info.tsx>) |

### 3D look

| ID / style | Visual treatment | Drawing source |
| --- | --- | --- |
| `57-low-poly-island` — Low-poly island | Faceted low-poly 3D: the cup sits on a tiny island with palm trees in a polygon sea. | [island-and-bricks.ts](</home/kiki/OpenBot/Shared/animation-skill-management/sources/deenukhan--animation-styles--sparse/src/styles/3d/island-and-bricks.ts>) |
| `58-brick-toy` — Brick toy | Everything built from toy bricks and studs on a green baseplate. | [island-and-bricks.ts](</home/kiki/OpenBot/Shared/animation-skill-management/sources/deenukhan--animation-styles--sparse/src/styles/3d/island-and-bricks.ts>) |
| `59-glass-product` — Glass product | A clear glass kettle and cup lit like a product shot, with refraction and glow. | [glass.ts](</home/kiki/OpenBot/Shared/animation-skill-management/sources/deenukhan--animation-styles--sparse/src/styles/3d/glass.ts>) |
| `62-claymation` — Claymation | Lumpy plasticine shapes with fingerprints, stepped like stop-motion. | [clay-and-lidar.ts](</home/kiki/OpenBot/Shared/animation-skill-management/sources/deenukhan--animation-styles--sparse/src/styles/3d/clay-and-lidar.ts>) |
| `80-lidar-survey` — Lidar survey | A glowing 3D point cloud, like a laser scan, in blue and gold. | [clay-and-lidar.ts](</home/kiki/OpenBot/Shared/animation-skill-management/sources/deenukhan--animation-styles--sparse/src/styles/3d/clay-and-lidar.ts>) |

### Cinema eras

| ID / style | Visual treatment | Drawing source |
| --- | --- | --- |
| `70-silent-film` — Silent film | Black and white 1920s film: grain, flicker, scratches and a stage curtain. | [graphic-and-cinema.tsx](</home/kiki/OpenBot/Shared/animation-skill-management/sources/deenukhan--animation-styles--sparse/src/styles/graphic-and-cinema/graphic-and-cinema.tsx>) |
| `71-newsreel` — Newsreel | Sepia 1940s newsreel with a slanted headline banner and film damage. | [graphic-and-cinema.tsx](</home/kiki/OpenBot/Shared/animation-skill-management/sources/deenukhan--animation-styles--sparse/src/styles/graphic-and-cinema/graphic-and-cinema.tsx>) |

### Screens and science

| ID / style | Visual treatment | Drawing source |
| --- | --- | --- |
| `64-pixel-art-rpg` — Pixel art RPG | Chunky pixel sprites and stepped motion in a cosy room, with a game dialogue box. | [pixel.tsx](</home/kiki/OpenBot/Shared/animation-skill-management/sources/deenukhan--animation-styles--sparse/src/styles/screens/pixel.tsx>) |
| `81-microscope` — Microscope | The chai seen through a microscope: a round lens view of bubbles and specks. | [microscope.tsx](</home/kiki/OpenBot/Shared/animation-skill-management/sources/deenukhan--animation-styles--sparse/src/styles/screens/microscope.tsx>) |
| `84-hologram-hud` — Hologram HUD | A cyan sci-fi hologram with wireframes, readouts and a fill gauge. | [hologram.tsx](</home/kiki/OpenBot/Shared/animation-skill-management/sources/deenukhan--animation-styles--sparse/src/styles/screens/hologram.tsx>) |
| `85-circuit-board` — Circuit board | A green circuit board where the chai flows along glowing copper traces. | [circuit.tsx](</home/kiki/OpenBot/Shared/animation-skill-management/sources/deenukhan--animation-styles--sparse/src/styles/screens/circuit.tsx>) |

### Abstract

| ID / style | Visual treatment | Drawing source |
| --- | --- | --- |
| `87-liquid-motion` — Liquid motion | Smooth, bouncy, glossy shapes that stretch and settle like liquid. | [abstract.tsx](</home/kiki/OpenBot/Shared/animation-skill-management/sources/deenukhan--animation-styles--sparse/src/styles/print-and-abstract/abstract.tsx>) |
| `89-generative-abstract` — Generative abstract | Thousands of tiny strokes in a flow field that form the kettle, pour and cup. | [abstract.tsx](</home/kiki/OpenBot/Shared/animation-skill-management/sources/deenukhan--animation-styles--sparse/src/styles/print-and-abstract/abstract.tsx>) |

## Narrative and visual style guides — all 33

These combine aesthetics with presentation formats. “Free” means an open visual choice, not a fixed look. The brand guide includes Apple, Samsung, Ferrari, Nike and Spotify reference presets plus supplied DESIGN.md; they are references for design traits, not affiliations or bundled brand assets.

| ID | Guide / format | Source |
| --- | --- | --- |
| `arcade` | 16-bit arcade | [guide](</home/kiki/OpenBot/Shared/animation-skill-management/sources/Changroro--code-video/references/styles/arcade.md>) |
| `beat` | beat-synced footage | [guide](</home/kiki/OpenBot/Shared/animation-skill-management/sources/Changroro--code-video/references/styles/beat.md>) |
| `blueprint` | blueprint | [guide](</home/kiki/OpenBot/Shared/animation-skill-management/sources/Changroro--code-video/references/styles/blueprint.md>) |
| `brand` | brand design language (Apple, Samsung, Ferrari, Nike, Spotify presets, or any site's DESIGN.md) | [guide](</home/kiki/OpenBot/Shared/animation-skill-management/sources/Changroro--code-video/references/styles/brand.md>) |
| `collage` | torn-paper collage | [guide](</home/kiki/OpenBot/Shared/animation-skill-management/sources/Changroro--code-video/references/styles/collage.md>) |
| `comic` | hero comic | [guide](</home/kiki/OpenBot/Shared/animation-skill-management/sources/Changroro--code-video/references/styles/comic.md>) |
| `comicbook` | comic book issue (cover, page turns, splash pages) | [guide](</home/kiki/OpenBot/Shared/animation-skill-management/sources/Changroro--code-video/references/styles/comicbook.md>) |
| `detective` | detective evidence board | [guide](</home/kiki/OpenBot/Shared/animation-skill-management/sources/Changroro--code-video/references/styles/detective.md>) |
| `documentary` | documentary case file | [guide](</home/kiki/OpenBot/Shared/animation-skill-management/sources/Changroro--code-video/references/styles/documentary.md>) |
| `free` | free | [guide](</home/kiki/OpenBot/Shared/animation-skill-management/sources/Changroro--code-video/references/styles/free.md>) |
| `handdrawn` | hand-drawn + 8-bit minis (default) | [guide](</home/kiki/OpenBot/Shared/animation-skill-management/sources/Changroro--code-video/references/styles/handdrawn.md>) |
| `infomercial` | home-shopping infomercial | [guide](</home/kiki/OpenBot/Shared/animation-skill-management/sources/Changroro--code-video/references/styles/infomercial.md>) |
| `lyric` | lyric music video | [guide](</home/kiki/OpenBot/Shared/animation-skill-management/sources/Changroro--code-video/references/styles/lyric.md>) |
| `manual` | assembly manual | [guide](</home/kiki/OpenBot/Shared/animation-skill-management/sources/Changroro--code-video/references/styles/manual.md>) |
| `mathlecture` | math proof lecture | [guide](</home/kiki/OpenBot/Shared/animation-skill-management/sources/Changroro--code-video/references/styles/mathlecture.md>) |
| `motion` | brand motion graphics | [guide](</home/kiki/OpenBot/Shared/animation-skill-management/sources/Changroro--code-video/references/styles/motion.md>) |
| `museum` | museum exhibit tour | [guide](</home/kiki/OpenBot/Shared/animation-skill-management/sources/Changroro--code-video/references/styles/museum.md>) |
| `neon` | neon sign | [guide](</home/kiki/OpenBot/Shared/animation-skill-management/sources/Changroro--code-video/references/styles/neon.md>) |
| `news` | breaking-news broadcast | [guide](</home/kiki/OpenBot/Shared/animation-skill-management/sources/Changroro--code-video/references/styles/news.md>) |
| `particles` | particles | [guide](</home/kiki/OpenBot/Shared/animation-skill-management/sources/Changroro--code-video/references/styles/particles.md>) |
| `rpg` | 16-bit RPG quest | [guide](</home/kiki/OpenBot/Shared/animation-skill-management/sources/Changroro--code-video/references/styles/rpg.md>) |
| `sand` | sand art chronicle | [guide](</home/kiki/OpenBot/Shared/animation-skill-management/sources/Changroro--code-video/references/styles/sand.md>) |
| `scrapbook` | scrapbook | [guide](</home/kiki/OpenBot/Shared/animation-skill-management/sources/Changroro--code-video/references/styles/scrapbook.md>) |
| `splitflap` | split-flap board | [guide](</home/kiki/OpenBot/Shared/animation-skill-management/sources/Changroro--code-video/references/styles/splitflap.md>) |
| `sports` | sports broadcast | [guide](</home/kiki/OpenBot/Shared/animation-skill-management/sources/Changroro--code-video/references/styles/sports.md>) |
| `storybook` | picture storybook | [guide](</home/kiki/OpenBot/Shared/animation-skill-management/sources/Changroro--code-video/references/styles/storybook.md>) |
| `terminal` | CRT terminal | [guide](</home/kiki/OpenBot/Shared/animation-skill-management/sources/Changroro--code-video/references/styles/terminal.md>) |
| `thermal` | thermal receipt | [guide](</home/kiki/OpenBot/Shared/animation-skill-management/sources/Changroro--code-video/references/styles/thermal.md>) |
| `trailer` | movie trailer | [guide](</home/kiki/OpenBot/Shared/animation-skill-management/sources/Changroro--code-video/references/styles/trailer.md>) |
| `transit` | transit map | [guide](</home/kiki/OpenBot/Shared/animation-skill-management/sources/Changroro--code-video/references/styles/transit.md>) |
| `uimorph` | UI morph | [guide](</home/kiki/OpenBot/Shared/animation-skill-management/sources/Changroro--code-video/references/styles/uimorph.md>) |
| `weather` | TV weather forecast | [guide](</home/kiki/OpenBot/Shared/animation-skill-management/sources/Changroro--code-video/references/styles/weather.md>) |
| `whiteboard` | whiteboard lecture | [guide](</home/kiki/OpenBot/Shared/animation-skill-management/sources/Changroro--code-video/references/styles/whiteboard.md>) |

## Gallery looks — all 21

From the pinned claude-video-2 reference gallery. Several titles name the demonstration story or UI format rather than a distinct medium. Listed media availability is not a verified local render.

| ID / look | Suggested subject from source | Source |
| --- | --- | --- |
| `paper-world` — Cut-paper world | Story openers, travel, calm brand films | [style guide](</home/kiki/OpenBot/Shared/animation-skill-management/sources/ItsssssJack--claude-video-2--sparse/styles/paper-world/STYLE.md>) |
| `ink-line` — One ink line | Brand stings, calm intros, one idea into the next | [style guide](</home/kiki/OpenBot/Shared/animation-skill-management/sources/ItsssssJack--claude-video-2--sparse/styles/ink-line/STYLE.md>) |
| `weather-widget` — One widget, every sky | App and product UI promos, change over time | [style guide](</home/kiki/OpenBot/Shared/animation-skill-management/sources/ItsssssJack--claude-video-2--sparse/styles/weather-widget/STYLE.md>) |
| `data-story` — Where viewers leave | Charts, data stories, before and after | [style guide](</home/kiki/OpenBot/Shared/animation-skill-management/sources/ItsssssJack--claude-video-2--sparse/styles/data-story/STYLE.md>) |
| `swiss-kinetic` — Swiss kinetic type | Kinetic type, music, bold titles | [style guide](</home/kiki/OpenBot/Shared/animation-skill-management/sources/ItsssssJack--claude-video-2--sparse/styles/swiss-kinetic/STYLE.md>) |
| `particle-field` — Ten thousand points | AI and science topics, reveals, portraits | [style guide](</home/kiki/OpenBot/Shared/animation-skill-management/sources/ItsssssJack--claude-video-2--sparse/styles/particle-field/STYLE.md>) |
| `growing-city` — A city that grows | Growth stories, milestones, worlds that build | [style guide](</home/kiki/OpenBot/Shared/animation-skill-management/sources/ItsssssJack--claude-video-2--sparse/styles/growing-city/STYLE.md>) |
| `explainer-diagram` — How an AI makes a video | Workflows, how it works, tool explainers | [style guide](</home/kiki/OpenBot/Shared/animation-skill-management/sources/ItsssssJack--claude-video-2--sparse/styles/explainer-diagram/STYLE.md>) |
| `time-travel` — 30,000 years in 15 seconds | History, timelines, then and now | [style guide](</home/kiki/OpenBot/Shared/animation-skill-management/sources/ItsssssJack--claude-video-2--sparse/styles/time-travel/STYLE.md>) |
| `editor-ui` — Edited in a pro editor | AI edits my video, intros, before and after | [style guide](</home/kiki/OpenBot/Shared/animation-skill-management/sources/ItsssssJack--claude-video-2--sparse/styles/editor-ui/STYLE.md>) |
| `motion-app-ui` — Animated in a motion app | Easing and keyframe explainers, title launches | [style guide](</home/kiki/OpenBot/Shared/animation-skill-management/sources/ItsssssJack--claude-video-2--sparse/styles/motion-app-ui/STYLE.md>) |
| `design-app-ui` — A thumbnail, designed | Design tool demos, thumbnails, layout builds | [style guide](</home/kiki/OpenBot/Shared/animation-skill-management/sources/ItsssssJack--claude-video-2--sparse/styles/design-app-ui/STYLE.md>) |
| `audio-app-ui` — Scored in a music app | Music and audio demos, beat sync | [style guide](</home/kiki/OpenBot/Shared/animation-skill-management/sources/ItsssssJack--claude-video-2--sparse/styles/audio-app-ui/STYLE.md>) |
| `swiss-grid` — Swiss grid | Titles, product facts, launch cards | [style guide](</home/kiki/OpenBot/Shared/animation-skill-management/sources/ItsssssJack--claude-video-2--sparse/styles/swiss-grid/STYLE.md>) |
| `editorial-paper` — Editorial paper | Data, charts, what the numbers say | [style guide](</home/kiki/OpenBot/Shared/animation-skill-management/sources/ItsssssJack--claude-video-2--sparse/styles/editorial-paper/STYLE.md>) |
| `midnight-grid` — Midnight grid | Tech explainers, diagrams, flows | [style guide](</home/kiki/OpenBot/Shared/animation-skill-management/sources/ItsssssJack--claude-video-2--sparse/styles/midnight-grid/STYLE.md>) |
| `paper-cut` — Paper cut | Title cards, gentle brand moments, loops | [style guide](</home/kiki/OpenBot/Shared/animation-skill-management/sources/ItsssssJack--claude-video-2--sparse/styles/paper-cut/STYLE.md>) |
| `risograph` — Risograph | Events, music, playful promos | [style guide](</home/kiki/OpenBot/Shared/animation-skill-management/sources/ItsssssJack--claude-video-2--sparse/styles/risograph/STYLE.md>) |
| `blueprint` — Blueprint | How things work, product parts | [style guide](</home/kiki/OpenBot/Shared/animation-skill-management/sources/ItsssssJack--claude-video-2--sparse/styles/blueprint/STYLE.md>) |
| `graphite-ui` — Graphite UI | Software launches, feature reveals | [style guide](</home/kiki/OpenBot/Shared/animation-skill-management/sources/ItsssssJack--claude-video-2--sparse/styles/graphite-ui/STYLE.md>) |
| `poster-pop` — Poster pop | Hooks, Shorts, countdowns, big claims | [style guide](</home/kiki/OpenBot/Shared/animation-skill-management/sources/ItsssssJack--claude-video-2--sparse/styles/poster-pop/STYLE.md>) |

## Additional named references — 3

| Look | Visual treatment | Source |
| --- | --- | --- |
| Living ink / line-art scenes | Thin ink illustrations with character walks, environmental action and day/night changes. | [reference](</home/kiki/OpenBot/Shared/animation-skill-management/sources/JDhruv14--line-art-animation/SKILL.md>) |
| Documentary halftone paper collage (Vox reference) | Halftone photo cut-outs, scissor borders, torn paper and stepped movement. | [reference](</home/kiki/OpenBot/Shared/animation-skill-management/sources/Melvynx--video-agent-skills/skills/vox/SKILL.md>) |
| Paper-style talking-head edit | A camera card, textured paper boards, counters and word-timed captions. | [reference](</home/kiki/OpenBot/Shared/animation-skill-management/sources/Melvynx--video-agent-skills/skills/short-editing/SKILL.md>) |

## Service-dependent template references — 5

The HyperFrames source lists these Pro templates; their template contents were not fetched and no service was activated. They are reference names only. A future request must establish availability, cost and authorization before any service use.

| Template ID | Source label | Listing |
| --- | --- | --- |
| `collage-explainer` | Collage Explainer | [source listing](</home/kiki/OpenBot/Shared/animation-skill-management/sources/heygen-com--hyperframes--sparse/skills/style-sampling/SKILL.md>) |
| `finance-explainer` | Finance Explainer | [source listing](</home/kiki/OpenBot/Shared/animation-skill-management/sources/heygen-com--hyperframes--sparse/skills/style-sampling/SKILL.md>) |
| `animated-science-explainer` | Animated Science Explainer | [source listing](</home/kiki/OpenBot/Shared/animation-skill-management/sources/heygen-com--hyperframes--sparse/skills/style-sampling/SKILL.md>) |
| `3d-brand-explainer` | 3D Brand Explainer | [source listing](</home/kiki/OpenBot/Shared/animation-skill-management/sources/heygen-com--hyperframes--sparse/skills/style-sampling/SKILL.md>) |
| `3d-true-crime` | 3D True Crime | [source listing](</home/kiki/OpenBot/Shared/animation-skill-management/sources/heygen-com--hyperframes--sparse/skills/style-sampling/SKILL.md>) |

## Motion vocabulary to pair with a style

These are techniques, not additional catalog aesthetics. Pick only what serves the shot. Source: [motion-video-director sections 5–7](.agents/skills/motion-video-director/SKILL.md), [choreograph](.agents/skills/choreograph/SKILL.md), [animation-principles](.agents/skills/animation-principles/SKILL.md) and [morphing-icons](.agents/skills/morphing-icons/SKILL.md). Interactive-UI timing rules apply to UI; they do not impose a universal length on film shots.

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

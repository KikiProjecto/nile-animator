# Camera, staging and motion reference

This is a practical vocabulary and decision guide, not an instruction to use every move. Local source paths and hashes are in [sources.json](sources.json). Perspective/lens/focus distinctions were checked against the official [Blender camera manual](https://docs.blender.org/manual/en/latest/render/cameras.html). Apply the API of the project's installed engine version.

## Separate mechanics, framing and treatment

| Camera choice | Mechanics | Useful purpose and check |
| --- | --- | --- |
| Locked camera | Position, aim and lens remain fixed | Prove acting, geography or a visual joke without competing movement. |
| Pan | Rotate aim horizontally about the camera position | Follow or reveal; preserve lead room and a readable destination. |
| Tilt | Rotate aim vertically | Reveal height or shift attention; inspect head/foot crop through the move. |
| Roll | Rotate around the viewing axis | Deliberate disorientation or graphic transition; a Dutch angle alone is a framing state. |
| Dolly in | Translate camera toward a subject | Emphasize a discovery; viewpoint and parallax must actually change. |
| Dolly out | Translate away | Reveal context or consequence; compose the newly exposed space. |
| Truck left/right | Translate laterally | Show spatial relationships; near and far objects move differently in perspective. |
| Pedestal up/down | Translate vertically | Change viewing height; distinct from tilting at a fixed position. |
| Crane/jib path | Coupled rise/fall and lateral/depth movement | Reveal a world or change scale while retaining the focal subject. |
| Arc | Travel around part of a subject | Reveal another side; inspect silhouettes and background tangencies. |
| Orbit | Travel around a target with deliberate aim | Product/relationship coverage; check back sides and card-facing limits. |
| Fly-through | Travel through a planned spatial route | Explain environment layout; check clearances and camera clipping. |
| Lead tracking | Travel ahead of a moving subject | Preserve face and destination tension; distinguish subject and camera speed. |
| Follow tracking | Travel behind a subject | Share discovery; maintain safe distance and visible path. |
| Parallel tracking | Travel alongside a subject | Make speed/effort readable; do not hide foot contact. |
| Group framing | Fit bounds of several subjects | Protect important members and interactions rather than averaging positions blindly. |
| Rise-and-reveal | Translate up around an occluder | Reveal a previously hidden fact; show a clear before/after. |
| Foreground reveal | Move past foreground geometry/layers | Establish depth and unveil the subject; prevent accidental wipes over key acting. |
| Push-through | Move through an authored opening | Connect spaces; prove the opening exists and avoid geometry intersections. |
| Optical zoom | Change focal length/FOV, camera stays put | Reframe attention; do not describe uniform image scaling as a spatial dolly. |
| Snap zoom | Rapid intentional FOV change | Comic or urgent emphasis; ensure the landing remains readable. |
| Dolly zoom | Couple distance and FOV to retain subject size | Alter background perspective; test projected subject bounds, not two unrelated curves. |
| Rack focus | Move the focal plane | Transfer attention between depths; the new subject must become meaningfully legible. |
| Focus follow | Track a moving subject's focal distance | Preserve an intentional subject; avoid focus hunting or blur covering contact. |
| Whip pan | Fast pan with an authored landing | Connect directions or interrupt rhythm; motion blur is treatment, not the whole transition. |
| Motivated handheld | Small coherent motion on a stable base path | Communicate a human observer; avoid independent random jitter on every axis. |
| Impact shake | Short impulse plus decaying recovery | Respond to an actual event; protect legibility and avoid permanent tremor. |
| Overshoot and settle | Pass then recover to a target | Characterful punctuation when genre permits; not automatic for every camera. |
| Continuous take | One planned path with multiple attention handoffs | Preserve geography, action and transitions; not a licence for aimless movement. |
| Match move/cut | Align movement or composition across shots | Maintain eye trace or connect ideas; cut continuity still needs checking. |
| Parallax staging | Distinct depth/layer separation | Make space readable; it is a spatial outcome, not a synonym for zoom. |
| Speed ramp | Change time mapping intentionally | Shape emphasis; re-evaluate motion blur, audio and contact timing. |

Shot size is a separate choice: establishing wide, wide, full-body, medium, close-up, extreme close-up, insert and detail. Viewpoint is another: eye-level, high/low, overhead, ground-level, over-shoulder, POV, two-shot, profile, frontal and three-quarter. None guarantees a particular emotion without context.

## Coverage and continuity

Sketch a floor plan, action axis, travel direction, entrances, look targets and prop locations. Establish geography before obscuring it. Preserve eyelines and screen direction; if crossing the axis is intentional, provide a readable reorientation. Use reaction shots and inserts to show consequences, not to conceal missing causal action.

Give a move a reason, subject, initial composition, path, aim target, lens/focus state, acceleration/braking, landing composition and readable hold. A fixed hold, linear travel or stepped pose may be correct. UI spring constants and short interface-duration rules are not universal film laws.

Frame the complete action envelope: hands, feet, hero props, airborne peaks, crouched knees, foreground occluders and text. Check at native size and the intended small viewing size. A 2.5D card may expose its flat side in an orbit; constrain the camera or build suitable geometry instead of claiming volumetric characters.

## Performance and scene motion

Use **notice/think → anticipate/shift support → act → contact/peak → react → recover/settle** as a diagnostic sequence. Omit or overlap phases deliberately for pace; do not impose the same durations on every gesture.

- Block clear silhouettes and lines of action. Use spacing, arcs, weight shifts, balance and contrasting poses before adding fine detail.
- Give the lead action priority. Supporting head/eye/shoulder motion, cloth, hair and loose props overlap according to their function and material.
- Keep planted feet stable and solve contacts in one coordinate space. Record held, shared, transferred, released and resting ownership explicitly.
- Separate locomotion from idle behavior. Walking needs coherent facing, root displacement, foot phase and stride speed; a sliding root with cycling legs is not grounded walking.
- Key dialogue acting around thought and emphasis; lip motion alone is not a performance. Avoid identical periodic pulses on every actor and object.
- Repeated actions need meaningful variation or escalation. Stillness and silence can make a reaction or payoff readable.

## Edit and transition reference

Use straight cuts for clear changes; cut on action, gaze, discovery or consequence. Match shape, position, color or movement when the connection is meaningful. J/L cuts let sound lead or outlast picture. Match spoken timing without forcing every sentence to begin and end with a shot.

Dissolves suggest an intended connection or passage; wipes/occlusion cuts use a visible crossing; graphic morphs need compatible forms and meaningful endpoints; smash cuts create contrast; motivated whip transitions require legible direction. Avoid stacking transition effects where a cut explains the idea better.

## Proof checks

Render the start, extreme, contact, cut and landing frames, then examine consecutive frames and original-speed playback when available. Check projected bounds, eye trace, clipping, silhouette and actor/card orientation. Test random/reverse seeks. For interactive rigs, test update order, delta handling, resize, disposal, input and reduced-motion behavior on the target surface.

For final film verification, analyze the principal picture separately from captions; inspect final-container motion around the hardest action. Camera motion alone must not satisfy a promised character-animation check. State any unavailable continuous playback or listening check.

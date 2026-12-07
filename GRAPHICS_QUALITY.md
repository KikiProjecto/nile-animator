# Nile graphics and animation quality contract

Read this before designing, building, reviewing or delegating an animation.
It applies to every agent working through Nile, every renderer and every new
resource pack. Current user choices control the visual style. Imported examples
and default settings cannot waive this contract. A written requirement is not
proof that a renderer or an agent met it: retain the evidence below.

## 1. Declare the scene before building

Record the requested style, actual technique (2D, 2.5D or modeled 3D), renderer
and version, units, frame rate, dimensions, delivery duration and color pipeline.
Choose the appropriate renderer for the look. Flat cut-out actors inside a 3D
set remain 2.5D even when they receive lighting and shadows.

Give every visible physical character and object a stable asset ID. In the
shot ledger record its purpose, scale, material, shadow behavior, receiver,
contact owner and animation state. Include small props and background objects;
do not audit only the hero. Large repeated populations can share one checked
setup, but their individual placement and contacts still need inspection.

## 2. Every physical asset has its own appropriate shadow

- Every visible physical character and object must participate in the scene's
  lighting. Enable cast, receive and self-shadow behavior where the technique
  supports it. Identify the light and receiving surface for each asset. A
  floor-wide dark ellipse or ambient-occlusion pass does not replace individual
  character and prop shadows.
- Ground feet, wheels and resting props with a contact shadow at the actual
  contact point. Preserve correct ownership when an object is picked up,
  handed over, thrown or dropped. The shadow must follow the object's position,
  pose, distance from its receiver and light direction throughout the action.
- Match direction, softness and intensity to the real light's size and distance.
  Check cast shadows on walls and other objects as well as floors. Airborne
  objects normally have a separated, softer shadow; their landing restores
  contact. Do not attach an unchanged ground blob to a jumping character.
- For 2D or cut-out characters, use separate per-asset shadow geometry or masks
  that track the pose and scene depth. Prevent transparent PNG rectangles,
  flipped silhouettes, doubled feet, z-fighting and shadows passing through a
  raised platform. Keep the chosen drawing style coherent.
- Glass, foliage, thin fabric and alpha cut-outs need the renderer's appropriate
  transmission or alpha shadow treatment. Transparent material does not justify
  an opaque black silhouette. Emissive surfaces and the sky have physically
  different behavior; describe it accurately.
- A shadow may be invisible because its receiver is outside the frame or no
  receiver lies along the light path. Record that reason for the asset and shot;
  never silently disable shadows to improve speed. If a required shadow cannot
  be produced, the shot fails quality acceptance until the setup is corrected.

Inspect shadow maps/ray settings at the delivery resolution. Correct acne,
peter-panning, detached contacts, jagged edges, leaks and temporal shimmer with
appropriate resolution, light bounds, bias, normal bias and sampling. Do not
hide a contact defect with excessive blur, darkness, bloom or fog. Ambient
occlusion supports small creases and contacts; it must not turn every corner
black or replace lighting.

## 3. Make 3D graphics materially and spatially convincing

- Use consistent real-world scale and believable proportions, with intentional
  stylization recorded in the style contract. Build visible thickness and edge
  treatment where the shot reveals it. Check normals, smoothing, intersections,
  topology, bevel highlights, silhouettes and close-up detail.
- Give materials meaningful roughness, metallic/transmission response and texture
  scale. Check UV seams, stretching, normal-map orientation, texel density and
  repetition at the closest camera distance. Avoid universal glossy plastic,
  texture swimming, moiré and detail that disappears at phone size.
- Establish a motivated key light, fill/bounce and separation where needed.
  Preserve readable faces and focal props without flattening depth. Use one
  controlled exposure and color pipeline; avoid accidental clipped highlights,
  crushed shadows and mid-shot exposure/white-balance jumps.
- Stage foreground, action plane and background with useful depth and occlusion.
  Environments need the surfaces, scale cues and contextual objects that explain
  the event. Avoid empty generic rooms, distracting clutter and repeated assets
  placed without a story purpose.
- Use perspective, lens, focus, depth of field and motion blur deliberately.
  Keep the focal action and captions readable. No camera clipping, impossible
  unexplained scale jumps, excessive blur, drifting focus or unmotivated shake.
  A camera move has an entry, destination, purpose and stable landing.
- Set antialiasing, render samples and denoising for the selected engine and
  hardware budget. Inspect noise, ghosting, banding, fireflies, edge crawl,
  flicker and compression after encoding. More polygons or samples alone do not
  prove a better shot. Prefer reusable instances and efficient geometry while
  preserving visible quality.

## 4. Animate behavior, weight and causality

Every visible character and object has an intentional animation state for each
shot: acting, reacting, physically moving, or deliberately held. A stationary
building does not need artificial movement. A held expression is legitimate
when the story calls for it; camera drift and particles cannot stand in for
missing character performance.

For each important action define anticipation, initiation, contact, consequence,
follow-through and settle. Use readable silhouettes, balance, weight shifts,
center of mass and consistent acceleration. Feet do not slide or float during
planted phases. Hands stay attached to held props; contacts and releases occur
on the intended frames. Prevent penetrations, stretched limbs, sudden pose
snaps, teleporting props and unsupported bodies.

Give characters distinct objectives, gaze, expressions and reactions. Coordinate
eye direction, head turns, torso, limbs and secondary motion. Use overlapping
action and timing variation with a clear hierarchy; avoid synchronized idle
loops across an entire crowd. Constrain secondary motion so hair/clothes/props
do not intersect, vibrate or obscure the main action. Simulations must be
repeatable for seeking and export; bake or seed them when required.

Objects retain mass, orientation, velocity and collision/contact continuity.
Plan ownership transfers explicitly. Animate a visible mechanism when the story
explains a mechanism. Tie causal SFX to contact and narration/captions to the
actual measured audio. Keep normal-speed speech; adjust the staging or script
instead of accelerating narration to rescue an overfilled timeline.

## 5. Evidence gates for every agent

1. **Before production:** read this contract and the production entrypoint;
   record the shot/asset ledger and renderer limitations. Delegated briefs must
   include these requirements and the same acceptance criteria.
2. **Proof shot:** render the hardest representative lighting, contact, material,
   pose and camera setup. Review a full-resolution still and a motion segment.
   Cover every unique asset/shadow setup; reuse a proof only when its inputs and
   conditions are unchanged. A successful compile is insufficient.
3. **Per shot:** inspect the start/end, extreme poses, contacts/releases,
   occlusions, fast moves and cuts. Review motion as well as stills. Inspect
   actual frame continuity, including clean seeks/restarts and boundary frames.
4. **Final film:** check frames and motion from the encoded output. Perform full
   decode, stream/dimension/frame/duration checks, captions and audio alignment,
   integrated loudness and true peak, plus an honest listening-review status.
5. **Handoff:** provide the artifact paths, input/output hashes, reviewed time
   ranges, checks performed, defects fixed and remaining limits. The receiving
   agent checks the evidence before accepting completion.

Keep a concise `quality-review.md` inside the working project. Each shot row
records asset IDs, shadow/contact/material checks, action/camera evidence paths
and reviewed frames/time ranges, reviewer, result and open defects. Results are
`pass`, `fail` or `not checked`; unavailable inspection is never a pass. Rebind
evidence after changes to geometry, materials, light, rig, animation, camera,
timing or encoding. Do not reuse stale frames or approve a final film based on
an unbound contact sheet.

Missing required shadows, broken contact, unreadable acting, visible rendering
defects or missing evidence block final acceptance. Repair and review the
affected scope before calling it complete. If a capability is unavailable,
state the limitation and retain the failed/open state. Agent instructions and
automated checks can require this workflow; neither can guarantee artistic
quality or certify unobserved agent behavior.

## 6. Keep the portable mechanism compact

Keep methods, small reusable assets, pinned inventories and efficient helpers in
the portable package. Keep runtime dependencies, models, generated caches and
proof renders in isolated project/lab locations. Preserve the existing compact
limits: **16 MiB archive, 48 MiB expanded, 12,000 members**. Measure the actual
built archive; do not increase limits or omit required resources silently.

This contract does not authorize installs, model/browser downloads, paid calls,
credential access, uploads or publishing. Keep Nile's existing production,
source-rights, full soundtrack and final-delivery requirements in force.

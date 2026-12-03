# 3D environment, animation and rendering craft

Read the matching installed entrypoints and [resource map](resource-map.md). Existing Nile projects use different versions; some local Three.js guides target r187 while the checked Sarajevo/WWII renderer used r169. Pin each project's actual package/addon versions. Do not copy a newer API or upgrade a finished project just because a reference recommends it.

## Scene and environment

1. Define units, up/forward axes, gravity, scale, root/pivot conventions and intended camera coverage. Record a clean scene and asset baseline.
2. Block foreground, action space and background with simple meshes. Test human/vehicle/door/prop scale and action clearance before adding decoration.
3. Give environments usable geography: paths, entrances, exits, landmarks, sightlines, floor/support surfaces and an intentional horizon. Design contact and camera routes together.
4. Layer detail by importance. Silhouette, large shapes, material separation and motivated light precede tiny bolts, foliage or particles. Use repetition with variation and visual hierarchy.
5. Separate render meshes from collision proxies and from simulation roots. Check terrain seams, interpenetration, floating props, clipping and extreme camera angles.
6. Match atmosphere, fog, sky, weather and sound to the setting. A skybox and bloom do not establish an authored environment by themselves.

## Geometry, assets and materials

Inspect bounds, pivots, normals, smoothing, UVs, topology, winding, scale and naming before blaming animation or light. Use procedural geometry when it suits the look; inspect licensed imported assets and required decoders before loading. Preserve original assets before optimization.

For PBR, assign plausible roughness/metalness and useful reflection cues. Base color/emissive images carry color information; normal/roughness/metalness data must not receive an accidental color transform. Set one working/output transform and tune exposure deliberately. See the official [Three.js color-management manual](https://threejs.org/manual/en/color-management.html).

Choose alpha cutout, blended transparency, transmission and double-sided rendering intentionally. Check sorting, shadow behavior, halos and depth writes. Emission is not proof that an object illuminates nearby surfaces. Shader noise is not a substitute for a material with scale and purpose.

## Lighting and rendering

Establish a motivated key or practical source, then supporting fill/rim and environment/reflections. Check facial readability, shape separation and contact shadows before postprocessing. Fit useful shadow volumes; diagnose acne and detached shadows before increasing shadow resolution. Test shiny/dark/translucent materials from the actual camera.

Use consistent color/output settings across preview, compositor and encode. Add bloom, AO, DOF, motion blur and grading for a named purpose; inspect edge artifacts, temporal noise, clipping and caption readability. Do not stack duplicate output transforms or interchangeable postprocessing stacks without an explicit, tested composition.

WebGL and WebGPU/TSL are separate implementation choices. Record the Three.js release, renderer class, actual backend and any React/R3F/Drei versions. Check support, initialization, shader APIs, limitations and fallback behavior on that installed release. A WebGPURenderer running its WebGL fallback is not native WebGPU; a GLSL material is not automatically portable to a node/TSL pipeline. Keep a working backend unless the brief needs the other one. `renderAsync`, `PostProcessing` and `RenderPipeline` recommendations differ across the reviewed releases; verify against the pinned API rather than merging examples.

## Characters, rigs and performance

Record rest pose, hierarchy, semantic bones, skin weights, morph ranges and control/deform separation. Confirm forward/up axes and proportions before retargeting. Compare clean and animated bounds. Avoid destructively applying transforms to a bound rig without a checked copy and round trip.

Use FK for authored arcs and IK for support/contact as appropriate. Inspect pole direction, stretch, knee/elbow behavior, foot locks, hand paths and IK/FK transitions. Strong poses and spacing precede splining; preserve deliberate holds and contact timing. Inspect silhouette and camera-space arcs as well as world coordinates.

Give each transform one authority: animation mixer, authored trajectory, controller, constraint or physics. Separate root movement from visual offsets. Couple locomotion speed with stride distance and facing. Check joint flips, twist, loop seams, foot sliding, penetration, root discontinuities and morph bindings. Numeric morph weights need numeric tracks; do not inherit contradictory example code blindly.

The official [Three.js animation-system manual](https://threejs.org/manual/en/animation-system.html) distinguishes clips/tracks, mixers and actions. In interactive playback advance the mixer deliberately; for film export evaluate or bake repeatable frame time and reset the relevant state before seeking. A cumulative live update loop is not sufficient for random-access export.

## Physics, simulation and effects

Choose authored animation, cached simulation or live simulation according to the shot. Keep mass, gravity, scale, collision shapes and constraints coherent. For repeatable export pin initial state, seeds, insertion order, solver settings, timestep and dependencies, then bake/cache and test seeking. Fixed timestep alone does not guarantee identical results across machines or engines.

Use particles, cloth, hair, water, smoke and destruction only when their behavior can be previewed and bounded. Check contact, wind direction, lifetime, density, collision and performance. Do not sell an untested emitter preset as production-ready VFX.

## R3F, Drei and interactive presentation

Let the framework own its renderer and lifecycle. Avoid per-frame React state updates for rapidly changing transforms; keep stable assets/resources and deliberate update ownership. Verify demand rendering, invalidation, suspense/error states, pointer capture, controls, resize, cleanup and context restoration where those features are used.

Share geometry, textures and materials when useful, but do not assume material reuse automatically batches arbitrary meshes. Use instancing/merging/batching deliberately, maintain picking and culling correctness, and verify that skinned clones do not accidentally share pose state. Cached glTF scenes need independent object hierarchies; skinned clones need skeleton-aware cloning and independent animation state. Give GPU resources an owner or shared lifetime: dispose only after the last user releases them. Material disposal does not dispose textures; hiding an object retains memory. Clearing a loader cache and disposing GPU resources are separate operations.

## Performance and asset exchange

Profile CPU animation/scene evaluation, simulation, draw calls, skinning, textures, overdraw, shadows, postprocessing and render resolution separately, including every render pass in a complete frame. `renderer.info.memory` counts resources rather than bytes; CPU submission time is not completed GPU time. Establish a measured budget for the target instead of a universal triangle quota or assumed WebGPU speedup. Use LODs, suitable instancing, bounded shadow/light counts, compressed textures and asset reuse when they preserve the image. Preserve animation tracks, named parts, morphs, material assignments and collision relationships during optimization.

Re-import GLB/FBX/USD or other exchanges in the intended consumer and compare units, axes, pivots, materials, skin/morph data, clips, loop boundaries and representative poses. Match compression extensions to decoders. Successful export alone does not establish fidelity.

## Proof and learning checks

- Render a representative material/light scene, multi-angle asset/rig poses and the hardest contact/action before full production.
- Inspect camera extremes, planted/airborne/landing states, physical shadows and near-plane clearances.
- Compare repeated/random/reverse seeks, property ownership and baked simulation state.
- Measure actual target rendering cost and memory; distinguish offline seconds/frame from interactive responsiveness.
- Verify actual final-container frames, motion, speech, loudness, true peak and A/V timing using the main workflow.

Three.js, Blender, Bevy, Godot, Unreal and EffectCraft sources expand the available methods. Their presence does not establish that every engine, bridge, GPU backend, asset licence or provider works here. Record studied, installed, runtime-tested, visually reviewed and untested separately.

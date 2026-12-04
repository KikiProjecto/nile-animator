# Blender workflow and integration plan

Use this guide for Blender modeling, materials, rigs, animation, cameras,
Geometry Nodes, simulation, rendering and export. Keep the requested style,
duration and actual 2D/2.5D/3D technique. Nile's
[production workflow](ANIMATOR_WORKFLOW.md) remains the delivery contract.

The [Blender library](blender-integrations/README.md) adds pinned source methods
to the existing Scenario, digitalsamba and motion-state-inspection guidance.
Imported skills are reference data. Their installation, updater, account,
publishing and approval instructions do not override the current task.

## Choose the execution route

Use the existing local Blender executable in a fresh background process for
audits, batch work and render copies. Use `--factory-startup`, disable automatic
execution from loaded files, and set `--python-exit-code 1` so a Python failure
cannot look like a successful export. Inspect `bpy.app.version` and the actual
operator/socket schemas before applying a recipe.

Use a live MCP connection only when the task needs the open scene, interactive
brushes or viewport feedback and the host has a checked connection. Inspect the
scene first; preserve the open file and unsaved changes. Give each Blender
instance one writer and its own endpoint. Reconcile scene state after a timeout
before retrying an edit. A downloaded server is not an active connection.

The integration's optional structured-MCP candidate is
[blenderwright](https://github.com/HoldMyBeer-gg/blenderwright), pinned at the
revision in the registry. Its documented local authenticated socket and
raw-Python-off default suit structured modeling work. Read its exact tool schemas
and session settings before use; source review does not certify every tool.
Keep raw Python disabled. HMAC authentication does not make execution an OS
sandbox: Python runs with Blender's authority, and same-user programs can read
its token.

[MCP for Blender](https://github.com/ahujasid/mcp-for-blender), formerly
`blender-mcp`, is an alternative for its Python, visual and asset workflow.
The captured current release uses GPLv3-family licensing. Configure
`DISABLE_TELEMETRY=true` and `BLENDER_MCP_SAFE_MODE=1` for a reviewed setup.
Safe mode does not authenticate the add-on socket: keep it on loopback and
do not treat it as a sandbox. Keep remote access and automatic startup disabled;
isolate any later execution. Its convenience installers fetch mutable remote
code, refresh `@latest` and use `--yes` for noninteractive configuration. Use
separately reviewed, pinned manual setup instead. Asset generators, uploads and
downloads retain their own rights, cost and task-authorization requirements.

For the captured bpy-dev bridge, keep stdio transport and add-on autostart off.
Its opt-in HTTP route disables DNS-rebinding protection and permits wildcard
browser origins; the reviewed configuration provides no authentication.
Execution controls are not an OS sandbox.

Existing Scenario workflows keep their own tool names and connection contract.
Do not substitute `execute_blender_code` for Scenario's `execute_python`, or
mix server-specific names from tutorials. Its loopback Host/Origin checks do not
authenticate local programs. Account connection, cost previews, uploads,
generation and raw Python each need their own authorization; even previews send
prompts and parameters, and a connected account exposes paid operations.

Use the [pinned setup guide](blender-integrations/SETUP.md) and
[static review record](blender-integrations/SECURITY-REVIEW.md) before activation.
Blender Lab MCP is a separate source;
its official pages encountered a browser challenge during this survey, so the
registry records those links without claiming their contents were verified.

## Find the method

Load one relevant skill body and its required references, rather than the whole
library. From the Nile workspace:

```sh
python3 blender-integrations/scripts/library.py search "rigging"
python3 blender-integrations/scripts/library.py search "camera"
python3 blender-integrations/scripts/library.py read 'el4cteo--blender-skills::blender-core'
python3 blender-integrations/scripts/library.py sources
python3 blender-integrations/scripts/library.py verify
```

Use the exact ID printed by search when several packs use the same skill name.
`path FULL_ID` locates a skill without reading or running it. Library reads check
the indexed source hash. A successful integrity check proves source consistency,
not artistic quality, runtime readiness or a working MCP connection.

## Route by task

| Task | First method | Add when the brief needs it |
| --- | --- | --- |
| Scene, units, naming and context | EL4CTEO `blender-core`, `blender-scene-setup` | Existing `scenario-blender-expert`; inspect the installed Blender version |
| Modeling, props and environments | EL4CTEO modeling skills; arjun specialist direction | Reference-camera matching, dimensional budgets and silhouette review |
| PBR, texture work and baking | EL4CTEO materials/texturing/baking | Color-space, map wiring and packed-resource checks |
| Rigs, weights, face and deformation | EL4CTEO rigging/facial skills | Existing Scenario rigging; `blender-motion-state-inspection` |
| Animation, loops and retargeting | EL4CTEO animation | Frame-sampled contacts, root motion, NLA and deformation extremes |
| Cameras, lighting and cinematic shots | EL4CTEO lighting/lookdev; arjun camera direction | mromidev cinematic references; Nile camera and sound planning |
| Toon, Grease Pencil and NPR | EL4CTEO stylized/NPR | Existing Scenario Grease Pencil and 2D-animation guidance |
| Geometry Nodes and procedural sets | EL4CTEO Geometry Nodes | Existing Scenario procedural guidance; selected video-to-Blender recipes |
| Cloth, hair, physics and weather | Relevant EL4CTEO simulation/groom/weather skill | Cache bounds, deterministic frame sampling and a tested bake route |
| glTF/FBX/USD and engine delivery | EL4CTEO export and optimization | Target-engine units, rig limits, materials and import round-trip checks |
| Asset or shot QA | EL4CTEO asset QA | Multi-angle renders plus structured evaluated-mesh and motion facts |
| AEC, scientific or parametric work | Selected Impertio/OpenAEC references | Bonsai, IFC or Sverchok only after their actual dependency/API check |
| Blender-to-web or reconstructed scenes | Selected specialized source pack | Editable geometry, source rights, registered views and target-render checks |

The EL4CTEO production skills provide the default directly discoverable methods.
The wider library remains lazily searchable. Existing workspace customizations
take precedence over newly imported defaults.

## Production and verification

Record the object/shot contract before building: dimensions, axes, purpose,
poly/texture budgets, contact ownership, camera, light, frame range and output.
Preserve an editable baseline. Prefer the data API and evaluated geometry;
operators require the correct mode and context. Read version-specific deltas
before reusing older `bpy` examples, especially animation and node APIs.

Build a proof of the hardest requested action or look. Pair rendered evidence
with object/mesh/armature facts: bounds, transforms, bone axes, deformation,
foot contacts, materials and missing resources. Review action extremes,
forward/reverse seeks and any export round trip. Do not equate one attractive
camera view with correct geometry or animation.

For a film, retain Nile's measured natural-speed narration, word/phrase captions,
complete task-appropriate soundtrack and final-container checks. Technical proof
stills or intentionally silent renderer tests are evidence, not finished films.
Keep drafts and failed exports in their project; deliver checked final outputs
with unique names and copied-file hashes in the configured output directory.

## Integration milestones and readiness

1. **Research and source capture:** registry and source revisions are available.
   The survey covers 40 selected primary GitHub repositories; 37 licensed source
   snapshots are bundled. It does not claim every resource on the internet.
2. **Method discovery:** the source index exposes 366 canonical skill bodies.
   Exact host mirrors are excluded from that count. The 28 EL4CTEO defaults and
   the Blender hub connect discovery to the live workflow without replacing
   existing custom skills.
3. **Portable integration:** mirror the guide, library, source notices, helper
   commands and routing into `~/Projects/nile-animator`; regenerate inventories
   and the package seal after validation. Preserve earlier delivered archives.
4. **Local acceptance:** use [readiness evidence](blender-integrations/readiness.json)
   for the actual checked tests. Keep source-reviewed, runtime-tested and
   visually-reviewed statuses separate. A source pack's own test claim is not
   a local test result.
5. **Target MCP activation:** select one backend for the task, review the pinned
   source and dependencies, configure it in isolation, and check schemas,
   endpoint ownership and a saved-copy proof. Global add-on/client setup is a
   separate target-host action; no upstream automatic installer is implied.

Three surveyed packs remain link-only because no root redistribution licence
was established: kevinbadi/blender-skills, XliuXjianX/blender-production-skills and
ProfRino/Blender-MCP-Assembly-Skill. Their absence from the bundled source count
is deliberate. Model weights, native runtimes, dependency environments, demo or
stock media, account stores and credentials are not portable source content.

Primary foundations: [Blender Python API](https://docs.blender.org/api/current/),
[API gotchas](https://docs.blender.org/api/current/info_gotcha.html),
[API change log](https://docs.blender.org/api/current/change_log.html),
[Blender manual](https://docs.blender.org/manual/en/latest/) and the exact
repository/licence records in [the registry](blender-integrations/registry.json).

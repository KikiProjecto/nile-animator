# Blender method library

Pinned Blender MCP and agent-skill references for live Nile and the portable
Nile Animator package. Start with [the workflow](../BLENDER_WORKFLOW.md); choose
one production route and load only the relevant methods.

The December 4, 2026 survey selected **40 primary GitHub repositories**, bundled
**37 licensed source snapshots** and indexed **366 canonical source skills**.
The initial integrity check covered **15,975 source files**. These are source
inventory results, not claims that every renderer, add-on or MCP tool works.
The survey is broad, not an exhaustive inventory of the internet.

## Use the library

```sh
python3 blender-integrations/scripts/library.py search "materials"
python3 blender-integrations/scripts/library.py search "animation"
python3 blender-integrations/scripts/library.py read 'el4cteo--blender-skills::blender-core'
python3 blender-integrations/scripts/library.py path 'el4cteo--blender-skills::blender-core'
python3 blender-integrations/scripts/library.py sources
python3 blender-integrations/scripts/library.py verify
```

Commands resolve paths relative to this library, so they also work when the
complete tree is captured in a relocated Nile package. Run them from that
tree's parent, or supply the helper's absolute path. Use exact search IDs when
names collide between packs. Reading a skill verifies its indexed hash and
prints its source identity; it does not execute the imported instructions.

## What to choose

- [EL4CTEO Blender Skills](https://github.com/EL4CTEO/blender-skills): default
  Blender 5.2+ production helpers, including core context, materials, rigging,
  animation, Geometry Nodes, export and asset QA. Its 28 skills are the directly
  discoverable default layer; preserve any existing local variant.
- [arjun988 Blender Skills](https://github.com/arjun988/blender-skills): 94
  specialist direction/style/pipeline methods. The `.cursor` mirror is retained
  as source where captured but is not counted as another 94 skills.
- [Impertio/OpenAEC skill package](https://github.com/Impertio-Studio/Blender-Bonsai-ifcOpenshell-Sverchok-Claude-Skill-Package):
  Blender/API and AEC methods, with optional Bonsai, IFC and Sverchok routes.
  Read version-specific advice before applying older snippets.
- [Scenario skills](https://github.com/scenario-labs/skills): Blender expert
  methods alongside Nile's existing local Scenario variants. Local scene tools
  and hosted paid generation have different names and authorization boundaries.
- [blenderwright](https://github.com/HoldMyBeer-gg/blenderwright): optional
  structured-MCP candidate, pinned with its matching add-on source. The reviewed
  release documents authenticated loopback transport and raw Python disabled by
  default. Live compatibility remains an acceptance test for the target host.
- [MCP for Blender](https://github.com/ahujasid/mcp-for-blender): alternative
  Python/visual/asset bridge, formerly `blender-mcp`. Read the captured licensing,
  telemetry and unauthenticated-socket contract before choosing it.
- [DCC MCP Blender](https://github.com/dcc-mcp/dcc-mcp-blender): typed DCC methods
  and domain skills for scene, nodes, materials, rigs, validation and delivery.
- [mromidev cinematic skills](https://github.com/mromidev/claude-blender-skills):
  car, forest and camera-shot production references. Their example footage and
  upstream timings are not a new film brief.

The registry also records specialized character, claymation, sculpt/reconstruction,
low-poly, papercraft, Blender-to-web, motion and scene-production packs, plus
alternative MCP implementations. Pick them by the requested deliverable rather
than by popularity or by how many tools their README advertises.

## Files and evidence

| File or directory | Purpose |
| --- | --- |
| `registry.json` | Source selection, fixed commits, licences, scope and verification limits |
| `skill-index.json` | Canonical skill IDs, source paths and exact entrypoint hashes |
| `sources/` | Licensed pinned code/documentation snapshots with original notices |
| `sources/*/SNAPSHOT.json` | Captured file hashes, archive identity and explicit omissions |
| `scripts/library.py` | Lazy search/read/path lookup and source-integrity verification |
| `readiness.json` | Actual local acceptance evidence and unperformed checks |
| `work/` | Local audit/test staging; not a portable dependency or source payload |

Preserve the snapshots byte-for-byte. Adapt behavior in Nile's own helpers and
guides, not by silently rewriting upstream examples. Refresh deliberately into a
new revision and regenerate indexes only after review. Package snapshotting may
store upstream Git ignore/attribute files as inert `.reference` files; the
library resolver accounts for that portable representation.

## Runtime and setup boundaries

Local Blender headless remains the default execution path. The library does not
activate a global add-on, edit a client account, start an unattended service or
run upstream setup/update scripts. For an optional MCP backend, review the pinned
source, use an isolated environment and matching server/add-on revision, inspect
its live schemas, and test a saved copy before touching production work.

For Blenderwright, keep raw Python disabled. HMAC authentication does not make
Python an OS sandbox: it executes with Blender's authority, and same-user
programs can read the token.

For the captured MCP for Blender route, turn off telemetry with
`DISABLE_TELEMETRY=true` and request `BLENDER_MCP_SAFE_MODE=1`. Those controls do
not authenticate its add-on socket or make Python a sandbox. Use loopback, keep
remote access and automatic startup disabled, and isolate any later execution.
Avoid its convenience installers: they fetch mutable remote code, refresh
`@latest` and use `--yes` for noninteractive configuration. Use separately
reviewed, pinned manual setup.

For bpy-dev, keep stdio transport and add-on autostart off. Its opt-in HTTP route
disables DNS-rebinding protection and permits wildcard browser origins; no
authentication is demonstrated by the reviewed configuration. Its execution
controls are not an OS sandbox.

Scenario's loopback Host/Origin checks do not authenticate local programs.
Account connection, cost previews, uploads, generation and raw Python each
remain separately gated. Cost previews transmit prompts and parameters; a
connected account exposes paid operations. Existing Scenario and other
configured servers retain their own tokens and schemas; no credentials belong
in this library.

Read [SETUP.md](SETUP.md) and [SECURITY-REVIEW.md](SECURITY-REVIEW.md) for the
pinned setup route and static-review evidence before activation.

Official Blender API documentation was browser-reviewed at version 5.3. The
Blender Lab MCP project and product pages encountered a browser challenge, so
they are recorded as unverified links. Independent mirrors are not described as
official Blender releases.

The three link-only packs are
[kevinbadi/blender-skills](https://github.com/kevinbadi/blender-skills),
[XliuXjianX/blender-production-skills](https://github.com/XliuXjianX/blender-production-skills)
and [ProfRino/Blender-MCP-Assembly-Skill](https://github.com/ProfRino/Blender-MCP-Assembly-Skill).
No root redistribution licence was established during the survey. Their public
availability is not treated as permission to bundle them.

Excluded payloads include native executables, installed dependency trees, model
weights, private state and standalone demo/stock media. Original notices and
per-source terms remain authoritative; there is no blanket licence for the
combined library. A runtime-tested subset, source inspection, sampled visual
review and human listening are separate evidence states. Use `readiness.json`
and the production project's acceptance record for the checks actually done.

Portable captures preserve manifest-listed source examples in folders named
`models` or `work`; these are source code/fixtures, not installed weights or
local test state. Manifest-listed public `.env.example` templates are retained
byte-for-byte as inert `.env.example.reference` files. Unlisted files, actual
credentials, runtime state and model weights retain their exclusions.

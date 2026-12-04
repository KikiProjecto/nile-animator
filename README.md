# Nile Animator

A portable agent skill for complete animation production: writing, reference
study, 2D/2.5D/real 3D scenes, voxel worlds, characters, cameras, motion graphics,
narration, captions, soundtrack, rendering and checked delivery.

The captured library contains **504 named skills**, the **117-entry animation
style catalog**, the separate **99-style Lemo catalog**, Nile's production and
creative-direction guides, source tools, pinned references and runtime manifests.
Counts describe the captured library, not certified renderers or unique aesthetics.
Captured December 4, 2026. No git contribution command was run to create it.

## Install with npx

Requires Node.js **22.20 or later** and Python **3.10 or later** for completion/integrity
checks. Run this from the project where your agent will use Nile:

```sh
npx skills add KikiProjecto/nile-animator
```

Choose **nile-animator** and your agent when prompted. The root skill includes
the entire nested library; do not add `--full-depth` or select hundreds of
reference skills separately. For a noninteractive Codex project installation:

```sh
DO_NOT_TRACK=1 npx skills add KikiProjecto/nile-animator --skill nile-animator --agent codex --yes
NILE_SKILL="$PWD/.agents/skills/nile-animator"
python3 "$NILE_SKILL/scripts/complete_install.py"
python3 "$NILE_SKILL/scripts/verify_package.py"
```

The completion step restores the original, checksum-checked `metadata.json`
source fixtures that the Skills CLI deliberately skips. It downloads nothing,
preserves existing files, and is safe to repeat. Run it before the full integrity
check. Other files are copied with the root skill, including scripts, guides,
templates and references. For installation across projects, add `--global`;
the default canonical directory is then `~/.agents/skills/nile-animator`.
Use the path printed by the CLI if you choose copy mode or another agent.
See the [Skills CLI reference](https://github.com/vercel-labs/skills#readme).

## Install with curl

Linux/macOS, with `curl` and Python **3.10 or later** already available:

```sh
curl -fsSL https://raw.githubusercontent.com/KikiProjecto/nile-animator/main/install.sh | sh
```

The default destination is `~/.agents/skills/nile-animator`. The installer fetches
the complete repository archive, checks its contents and package hashes, then
copies it into the skill directory. It refuses an existing installation, runs
no git command, and installs no renderer, account, model or service.
See [the package manifest](manifests/package-files.json) and
[verification report](manifests/verification.json) for measured payload size.

To inspect the installer first, select an agent or pin a reviewed commit/tag:

```sh
curl -fsSL -o /tmp/nile-animator-install.sh https://raw.githubusercontent.com/KikiProjecto/nile-animator/main/install.sh
sh /tmp/nile-animator-install.sh --target claude --scope user
# Replace REVIEWED_COMMIT_OR_TAG with the revision you checked:
sh /tmp/nile-animator-install.sh --ref REVIEWED_COMMIT_OR_TAG --target codex --scope user --dry-run
```

For a project installation use `--scope project --project /absolute/project`.
For an explicit parent directory use `--directory /absolute/skills`; the installer
appends `nile-animator`. Windows users can use the npx route and replace `python3`
with `py -3`. Restart the agent or reload its skills after installation, then
invoke `/nile-animator` if its host supports slash skills, or ask it to read
the installed `SKILL.md` directly.

These repository URLs require this prepared tree to be published to
`KikiProjecto/nile-animator` on the `main` branch. Packaging does not publish it;
the repository was not publicly accessible during the local checks.

## Blender workflow

The Blender extension surveys **40 selected repositories**, bundles **37 licensed
source snapshots** and indexes **366 canonical methods**. This is a broad selected
survey, not every Blender resource on the internet. Its **28 default production
skills** and new `blender-workflow` hub connect modeling, materials, rigs,
animation, cameras, Geometry Nodes, simulation, rendering, export and asset checks
to Nile's existing workflow. Existing local variants are preserved.

Start with [the portable Blender guide](docs/BLENDER.md). Set `NILE_SKILL` to
this package's installed directory or local checkout, then load the workflow
and relevant methods:

```sh
python3 "$NILE_SKILL/scripts/reference.py" read blender
python3 "$NILE_SKILL/scripts/reference.py" read skill:blender-workflow
python3 "$NILE_SKILL/scripts/reference.py" read skill:blender-core
python3 "$NILE_SKILL/scripts/reference.py" read skill:blender-asset-qa
```

Add `skill:blender-motion-state-inspection` for rigs, contacts, retargeting or
facing issues. Search the [pinned source library](references/nile/blender-integrations/README.md)
for specialist methods. Source availability and checked runtime readiness are
separate; selected MCP activation remains a separate target-host setup step.

## Use a local checkout

Start by asking your CLI agent to read [SKILL.md](SKILL.md). Native skill discovery
is optional; direct local-file loading works with any agent that supports it.

```sh
cd ~/Projects/nile-animator
python3 scripts/doctor.py
python3 scripts/reference.py search "threejs"
python3 scripts/reference.py read workflow
python3 scripts/verify_package.py
python3 scripts/install.py --target codex --scope user --dry-run
```

Run the chosen installation without `--dry-run` when its destination is right.
The copier preserves existing installations. It installs this whole folder and
does not run installers, download models, configure accounts or launch services.

- [CLI activation and generic loading](docs/CLI-AGENTS.md)
- [Installation commands by platform and renderer](docs/INSTALL.md)
- [Production operating guide](docs/OPERATING.md)
- [Library contents and every skill](docs/CONTENTS.md)
- [Audio, voice setup and measured captions](docs/AUDIO.md)
- [Original starter projects and complete export example](docs/EXAMPLES.md)
- [Capabilities, observed versions and limits](docs/CAPABILITIES.md)
- [Third-party rights and distribution scope](docs/DISTRIBUTION.md)
- [Sixteen integrated drawing and effects libraries](docs/CREATIVE-EFFECTS.md)
- [Blender skills, pinned sources and optional MCP setup](docs/BLENDER.md)
- [Verification evidence](docs/VERIFICATION.md)
- [User-run add and commit handoff](docs/GIT-HANDOFF.md)

This is the complete captured **source and guidance** setup. Large installed
dependencies, environments, model weights, process state and restricted standalone
media are separately inventoried rather than presented as portable dependencies.
The library includes third-party material with different licences; the combined
package is not covered by one blanket open-source licence. Read distribution
terms before sharing or selling it.

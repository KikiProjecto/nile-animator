# Install and update Nile with npx

Nile supports one installation method: the official Skills CLI, invoked by npx.
The same method handles project/user scope, agent selection, remote sources and
a reviewed local checkout. There is no separate Nile installer to maintain.

## Install

Prerequisites: Node.js 22.20.0 or newer, its npm/npx command, and Git. Use the
official installers for your operating system if these are missing. Nile's
reader, integrity checker and helpers additionally need Python 3.10 or newer.

From your intended project folder:

```sh
npx skills@1.10.1 add KikiProjecto/nile-animator --skill nile-animator --copy
```

Choose the target agent when prompted. The version is pinned to the CLI release
checked for this package. The first run can ask to fetch that CLI from npm;
inspect the package name before proceeding. Copy mode avoids depending on
cross-platform symbolic-link support.

Optional flags on that same command:

- `--agent codex` selects Codex directly; use the CLI's supported name for
  another agent or keep the interactive chooser.
- `--global` installs for the current user instead of the current project.
- `--yes` skips CLI prompts. Use it only for a reviewed destination; existing
  installations may be replaced. Back up customized skills before updating.

Use the destination printed by Skills CLI. Do not assume a host-specific path.
For an explicitly selected Codex project, the verified location is:

```sh
python3 -B .agents/skills/nile-animator/scripts/verify_compact.py
python3 -B .agents/skills/nile-animator/scripts/reference.py read workflow
python3 -B .agents/skills/nile-animator/scripts/rickstyle.py check
```

The final command is optional unless you intend to use Rickstyle. It checks the
local Blender/Pillow prerequisites and Rickstyle source hashes; it does not
install those prerequisites.

## A reviewed local checkout

Before a change is published, install its local path using the same npx method:

```sh
npx skills@1.10.1 add /path/to/nile-animator --skill nile-animator --copy
```

Quote a source path containing spaces. This works with a verified extracted
source snapshot as well as a checkout. An archive is a source backup, not a
second installation protocol. Remote commands receive the published GitHub
revision, not unpublished changes on another computer.

## Native CLI and updates

The installed bundle includes `bin/nile-animator`. Expose its bin folder on PATH
or invoke `scripts/nile_cli.py` directly, as shown in [CLI.md](CLI.md).
Skills installation does not automatically register an executable on PATH.

```sh
nile-animator explain
nile-animator style list
nile-animator audio list
nile-animator update --check
nile-animator update
```

Nile's updater stages the latest published repository through this same pinned
npx **add** route. It verifies and backs up only the invoked skill installation,
blocks local modifications and incompatible older snapshots, and restores the
backup if replacement fails. It never updates other installed skills or scopes.
Review the [update behavior and lock-file limits](CLI.md) before using it.
An unpublished local change is not available from the remote update command.
No automatic/background updater runs with Nile.

Installations from before packed references validate the physical package seal;
their verifier does not check the inner logical inventory. Keep the complete
reviewed package together during a format upgrade, then run the new installed
verifier to check every packed source. Do not replace individual verifier files
or bypass an integrity refusal. A fresh project or agent scope using the same
local-path npx command is also available; check that installation before retiring
an older customized copy. Packed installations retain the normal native update
route and verify staged data with the invoking installation's trusted helpers.

## Renderer and runtime prerequisites

Installing Nile gives workflows, reference guides and small runnable helpers.
It does not install Blender, FFmpeg, Pillow, fonts, browsers, MCP bridges,
accounts or models. Inspect what is already present:

```sh
python3 --version
node --version
git --version
ffmpeg -version
ffprobe -version
blender --version
python3 -B /path/to/installed/nile-animator/scripts/doctor.py
```

Choose one renderer for the brief. Check its official platform/licence guidance
and install only the dependencies that route needs. Rickstyle requires Blender
and Pillow in the Python environment used to run `rickstyle.py`; start with
[its small proof](RICKSTYLE.md). Render and review a representative mesh scene
before claiming that a target device is ready for production.

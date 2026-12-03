# Use Nile with a CLI agent

The portable entrypoint is [SKILL.md](../SKILL.md). Its references, scripts, templates and captured source library travel with the folder. An agent must be able to read local files and, for production, run the selected renderer or an equivalent authorized tool. Skill installation does not grant accounts, configure MCP servers, download models, or start background services.

## Direct loading works without native skill support

Keep the complete package at a stable location, then give the agent this prompt with the real absolute path:

```text
Read /absolute/path/to/nile-animator/SKILL.md and use Nile's production workflow for this task. Read only the relevant linked guides. Inspect the installed tools first, preserve existing work, and produce the requested deliverable with its verification evidence. My brief: [audience, language, duration, aspect ratio, style, references, soundtrack and output requirements].
```

Replace bracketed fields with the actual brief. The entrypoint can route an agent to the complete captured skill library without injecting every document into context. If the CLI cannot read a linked resource, stop that dependent operation and resolve the package path or use an explicitly documented equivalent. Do not pretend an unavailable skill, browser, provider or renderer ran.

`/nile-animator` is a requested skill name, not a universal CLI command. Some hosts expose a slash command, others use `$nile-animator`, a skills picker, an instruction file or a direct prompt. Confirm the current host's discovery mechanism; direct file loading remains the portable fallback.

## Install through the bundled copier

The [README installation guide](../README.md#install-with-npx) also covers
`npx skills add KikiProjecto/nile-animator` and the curl installer. A Skills CLI
copy needs `python3 scripts/complete_install.py` from the installed folder before
the package integrity check, because the CLI excludes source `metadata.json`
fixtures. The completion payload restores their exact captured bytes without
network access or overwriting existing files. The curl and bundled-copy routes
retain these files directly. Repository URLs require publication first.

From the package root, inspect the proposed destination before writing:

```sh
python3 scripts/install.py --target generic --scope project --project /absolute/path/to/film-project --dry-run
```

After reviewing the destination, omit `--dry-run`:

```sh
python3 scripts/install.py --target generic --scope project --project /absolute/path/to/film-project
```

The supported target selector is `generic`, `codex`, `claude`, `gemini` or `opencode`. Scope is `user` or `project`; supply `--project` for a project installation. Keep existing agent instruction files intact. Review the installer's help and reported destinations rather than assuming every agent release searches the same folders:

```sh
python3 scripts/install.py --help
```

`--directory /absolute/path/to/parent` selects an explicit installation parent when a host uses a custom directory. The copier refuses an existing destination; preserve that copy and choose a fresh location or review the intended update separately. It does not silently merge files into an older skill.

Do not register all captured subskills globally by default. One Nile entrypoint keeps discovery manageable and preserves the captured references as a coherent library. Install a captured component independently only when the task calls for it and its references/permissions remain intact.

## Codex

Preview either a user installation or one project's installation:

```sh
python3 scripts/install.py --target codex --scope user --dry-run
python3 scripts/install.py --target codex --scope project --project /absolute/path/to/film-project --dry-run
```

Run the chosen command again without `--dry-run`, then start or refresh the relevant Codex session so it can discover the skill. In a host that supports skill invocation:

```text
Use $nile-animator to create a 60-second English portrait animation with continuous natural-speed narration, varied purposeful camera coverage, word-timed captions, music and physical sound effects. Read my supplied reference across its full runtime before planning. Deliver the checked MP4 and editable source.
```

That example is a production brief, not a claim that every request must be exactly 60 seconds. Honor the actual user's length and language. If native discovery omits the skill, use the direct absolute-path prompt above. OpenAI-specific UI metadata is optional for another CLI; it does not change the skill's production contract.

## Claude Code

```sh
python3 scripts/install.py --target claude --scope user --dry-run
python3 scripts/install.py --target claude --scope project --project /absolute/path/to/film-project --dry-run
```

Review and run only the desired installation. Start a new session or refresh skills using the host's documented mechanism. Invoke the discovered skill by its name or tell Claude Code to read its actual `SKILL.md` path. Do not overwrite `CLAUDE.md` to install it; a short project instruction can point to Nile while preserving unrelated rules. Plugin marketplaces and upstream plugin installers are separate distribution options, not prerequisites for this portable package.

## Gemini CLI

```sh
python3 scripts/install.py --target gemini --scope user --dry-run
python3 scripts/install.py --target gemini --scope project --project /absolute/path/to/film-project --dry-run
```

Use the installer's destination report and the current CLI's own skills help to confirm native discovery. If that release does not support the expected skill directory, use an explicit `SKILL.md` prompt or a brief reference in the project's existing `GEMINI.md`. Do not infer a `/nile-animator` command from the folder name.

## OpenCode

```sh
python3 scripts/install.py --target opencode --scope user --dry-run
python3 scripts/install.py --target opencode --scope project --project /absolute/path/to/film-project --dry-run
```

Check the reported destination against the current host configuration, then run the chosen install without `--dry-run`. Invoke the discovered skill or provide its absolute `SKILL.md` path. An OpenCode agent's configured shell, permissions and model tools remain authoritative. Nile does not turn on another provider or change those settings.

## Other terminal agents and editors

Use `generic` installation or keep the repository in place. Add this small reference to the host's existing project instruction mechanism only when appropriate:

```text
For animation, video, narration, captions and motion work, read the Nile entrypoint at /absolute/path/to/nile-animator/SKILL.md. Follow the current brief and host permissions. Load the selected source guides progressively and verify the actual exported deliverables.
```

Keep that reference accurate if the package moves. Do not paste the entire reference library into the host's system prompt or impose Nile's video defaults on unrelated work. A CLI with no shell can still draft scripts, style contracts, shot ledgers and production plans, but cannot truthfully claim rendered or decoded output.

## Windows path and Python examples

Use `py -3` when `python3` is absent, quote paths containing spaces, and pass the actual destination:

```powershell
py -3 scripts/install.py --target codex --scope project --project 'C:\Films\My Film' --dry-run
```

For direct loading, use the absolute path the host can read. An agent inside WSL/container/remote execution sees that environment's filesystem, not every host path automatically. Copy the complete package or mount it deliberately rather than assuming `C:\...` and `/home/...` are interchangeable.

## First production session

The captured workspace is under `references/nile/`; captured components are under `references/nile/.agents/skills/`. Shared reference/media guidance is under `references/shared/`. Read those sources through the package's reference helper when their original machine paths need relocation:

```sh
python3 scripts/complete_install.py
python3 scripts/reference.py read workflow
python3 scripts/reference.py read styles
python3 scripts/reference.py read skill:threejs-scene-setup
python3 scripts/doctor.py --help
python3 scripts/new_project.py --help
```

The reference helper resolves package paths when reading; captured source bytes and their provenance remain intact. The Three.js and Blender starters live in `templates/threejs/` and `templates/blender/`; select them through `new_project.py` using `--engine threejs` or `--engine blender` and the destination arguments shown by its help. A template is a starting project, not a completed production or a claim that its runtime is installed.

1. Read the entrypoint and the selected workflow/style/renderer guides.
2. Inspect available executables, package locks, fonts, GPU/browser and disk space. Follow [INSTALL.md](INSTALL.md) only for missing route dependencies.
3. Record the brief and style contract, including actual 2D/2.5D/3D technique, duration, language, soundtrack and delivery location.
4. Study supplied references across the requested scope, and separate automatic analysis from visual review and listening.
5. Write narration and action/camera/sound beats together. Record natural-speed audio and measure it before fixing the timeline. For an exact 60-second brief, write enough original speech and action for the full minute; do not shorten the brief or speed up takes to hide an undersized script.
6. Render a representative proof shot and motion sample. Fix contact, framing, continuity and deterministic seeking before the full export.
7. Verify the final encoded file, including soundtrack/captions and final-file frame samples. State unavailable listening or playback checks honestly.

The skill's captured workflow contains project-specific lessons. Keep their scope: a particular film's overlay-exit time, casting or sound choice is not automatically a rule for every future film.

## Optional services and MCP tools

The skill can work through local file-based renderers. EffectCraft/FilmCraft/FigCraft, connected research tools, image generation, remote TTS or video providers can improve a suitable task when the current host actually supplies them. Discover their real tool schemas and active connection first. Do not invent tool names, endpoint URLs, model identifiers, prices or access.

When a provider is unavailable, continue with authorized local work and identify the specific blocked dependency. A reference to a provider inside a captured skill does not authorize a paid call, media upload, account change or publication. Keep credentials in the host's approved secure mechanism. Never copy them into the package or embed them in a project instruction file.

## Updating and removing an installation

Keep the original package and installed copy distinct. Record which snapshot a project used before replacing a skill or dependency. Review a new snapshot's manifest and licenses, then use the installer's documented behavior; do not overwrite an existing installation blindly or delete files it did not create. A fresh directory and explicit path switch can preserve reproducibility when an update changes a project's renderer contract.

Moving or removing the skill does not remove project files, rendered deliverables, model caches or third-party runtime installations. Treat cleanup as a separate scoped task. Native discovery and command syntax can change after this guide's **December 3, 2026** snapshot; direct entrypoint loading does not depend on a promised universal slash command.

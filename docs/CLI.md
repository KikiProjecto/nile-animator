# Nile command line

The installed skill includes its own small Python CLI. It reads the same local
catalogs and delegates production actions to the existing checked helpers.
No dependencies or renderers are installed when you read a guide.

## Make the command available

Install the payload once through the [single npx route](INSTALL.md). Set
`NILE_SKILL` to the actual installed folder printed by Skills CLI. For a Codex
project in a POSIX shell:

```sh
export NILE_SKILL="$PWD/.agents/skills/nile-animator"
export PATH="$NILE_SKILL/bin:$PATH"
nile-animator explain
```

These lines expose the bundled launcher in the current shell; they do not copy
another skill or modify shell configuration. To keep the command across shells,
put the two exports in your own shell configuration using an absolute install
path. Skills CLI copies skill files but does not register arbitrary commands.
Avoid adding multiple Nile installations to PATH; `command -v nile-animator`
shows the selected launcher.

The direct Python invocation is:

```sh
python3 -B /path/to/installed/nile-animator/scripts/nile_cli.py explain
```

Use Python 3.10+ in that line. The direct invocation also works on a filesystem
without executable bits. Read-only guide commands are ordinary Python, but
verification requires POSIX no-follow directory descriptors and native updates
currently require Linux with usable Bubblewrap (`bwrap`). Windows/macOS updater
and verifier support is not certified; unsupported platforms fail closed.

## Commands

| Command | Purpose | Effect |
| --- | --- | --- |
| `explain` or `commands` | Explain scope and show command table | Read only |
| `list` | Section counts and navigation | Read only |
| `list skills` | All 504 named skill guides | Read only |
| `list blender` | All 366 indexed Blender methods | Read only |
| `list routes` | Every short reference alias | Read only |
| `list files` | Every sealed payload file plus the seal | Read only |
| `search WORD` | Search guide and method catalogs | Read only |
| `read ID` | Read an exact alias, skill, method or bundled file | Read only |
| `style`, `audio`, `camera`, `blender`, `effects`, `workflow` | Open the corresponding guide | Read only |
| `style list`, `audio list`, etc. | Filter relevant catalog entries | Read only |
| `style QUERY`, `audio QUERY`, etc. | Search a topic or read an exact skill slug | Read only |
| `rickstyle` | Open the bundled Rickstyle guide | Read only |
| `rickstyle check` | Check source hashes and local prerequisites | Local checks |
| `rickstyle scaffold PATH` | Create a fresh 3D starter | Writes new project |
| `rickstyle preview PATH` | Run project scripts and render proof PNGs | Explicit rendering |
| `whatif`, `whatif list` | Browse the complete Stickman What-If source route | Read only |
| `stickman-whatif verify` | Check all six originals and sixteen guide extractions | Read only |
| `stickman-whatif scaffold PATH` | Copy complete source to a fresh external project | Writes new project, Linux atomic publication |
| `stickman-whatif doctor [PATH]` | Inspect source/project metadata and PATH tools | Read only, no runtime probe |
| `captions` | Open audio/timing guidance | Read only |
| `captions ARGS` | Create SRT from measured word events | Writes new SRT |
| `new PATH` | Create a Three.js/Blender starter | Writes new project |
| `doctor` | Inspect local renderer/audio prerequisites | Local checks |
| `verify` | Verify compact hashes, counts and limits | Read only |
| `verify-media ARGS` | Validate an actual media file | Local checks |
| `update --check` | Stage and verify latest GitHub payload | Network/temp files |
| `update` | Update only the invoking installed skill | Network, backup, replacement |
| `help COMMAND` | Show each command's arguments | Read only |

Examples:

```sh
nile-animator style list --query cartoon --all
nile-animator style rickstyle
nile-animator audio list --query sound --limit 10
nile-animator audio sound-effects
nile-animator read skill:blender-core
nile-animator search camera --limit 20 --offset 20
nile-animator list files --all --json
nile-animator help rickstyle
nile-animator help captions
```

Catalog tables show 30 entries by default. Use `--limit`, `--offset`, `--query`
or `--all`; JSON includes the total, full descriptions and exact bundled paths.
Markdown tables abbreviate long descriptions; `read ID` opens the full guide.
`list files --all`
is the exhaustive inventory; topic lists are keyword navigation, not a claim
that all matches are distinct visual styles or installed audio engines.

## Markdown and Glow

Read commands emit Markdown. On an interactive terminal, a separately installed
`glow` renders it automatically. `--render always` requests Glow even through a
pipe; `--render never` keeps plain Markdown. Missing or failed Glow falls back
to Markdown; `NO_COLOR` disables it. `--json` always emits clean JSON and never
invokes Glow for native read/update commands. The CLI does not install or
download Glow. Help/version output and delegated helpers retain their own
output contract; `doctor`, `verify`, `new`, `rickstyle`, `captions`, and
`verify-media` forward their arguments unchanged.

```sh
nile-animator explain --render always
nile-animator list skills --all --render never > nile-skills.md
nile-animator list skills --all --json > nile-skills.json
```

## Native JSON error contract

For native read, catalog and update commands, a failure requested with `--json`
returns exit code `2`, one JSON object on stdout, and no plain-text error on
stderr. Successful JSON shapes remain command-specific. Errors use:

```json
{"schema_version": 1, "status": "error", "error": {"code": "command_failed", "message": "Unknown skill: does-not-exist"}}
```

Invalid native parser arguments use `usage_error`; validation, filesystem,
acquisition and update failures use `command_failed`. Without `--json`, errors
remain human-readable on stderr. `--help`, `help` and `--version` are text;
helper commands keep their documented native output and exit codes.

## Explicit, isolated updates

`update` fetches the latest published default-branch snapshot of
`KikiProjecto/nile-animator` through the pinned npx Skills **add** command in an
bounded Linux acquisition environment described below. It never calls the
broad Skills `update` command,
which can redetect agents and touch multiple scopes. Project/user installs and
other skills remain separate: Nile updates only the folder containing the
invoked CLI, regardless of the current working directory.

Before replacement, Nile uses its current verifier to check the local install
and candidate, including compact bounds, all file hashes, indexed guides,
Rickstyle resources and the CLI contract. Modified, extra, missing or linked
files block an update; preserve/reconcile those changes first. Symlinked
invocation paths and ancestors are refused before acquisition. A source
checkout rooted at the skill, or a skill subtree tracked by an enclosing Git
repository, is refused. An untracked copied skill inside an ordinary Git
project remains supported; the enclosing-index check needs Git. The physical
installation device/inode is rechecked before replacement. A published version lacking the compact/CLI contract is refused
instead of downgrading the installation. Until these changes are published,
the older public revision cannot satisfy that check.

`update --check` downloads and verifies but does not replace the skill. A real
update takes an exclusive sibling lock, rechecks for local edits after the
download, retains the old tree in a unique `.nile-animator-backup-*/nile-animator`
sibling folder, then swaps in the checked candidate. A failed swap or final
verification restores the backup. Do not edit the skill during an update.
No automatic/background update runs, and no Git checkout, index or history is
modified. The updater neither executes fetched Python nor merges local edits.

The updater manages its own payload seal. It deliberately does not rewrite
third-party Skills lock files; those retain the last Skills-managed installation
record. Use Nile's `verify` and `update --check` for this install's current state.
Interrupted updates can leave a sibling lock or backup: inspect these before
removing a stale lock or restoring the retained tree. Do not delete a backup
until the new install is checked. Only the CLI's temporary staging tree is
automatically removed.

### Acquisition and verification bounds

Native `update` and `update --check` require Linux, `bwrap` with working PID/mount
namespaces, Node/npm/npx and Git. There is no unsandboxed fallback when these
requirements are unavailable. The sole acquisition command remains pinned
`npx --yes skills@1.10.1 add ... --skill nile-animator --agent codex --copy --yes`.
No new installer, broad updater or global dependency install is introduced.

Acquisition runs with a fresh environment and private temporary home/npm/Git
configuration, with no host home, runtime socket or credential-store bind.
System executables, libraries and the necessary DNS/CA configuration are read
only. Public network access is available for npm/Git acquisition. Payload hash
checks prove consistency, not publisher identity or that future publisher code
is harmless; the default-branch source moves by design.

The acquisition helper caps writable tmpfs at 512 MiB, individual files at
64 MiB, open descriptors at 128, processes at 64, CPU time at 180 s and
per-process virtual address space at 16 GiB. Node's old heap is capped at
256 MiB. A 300 s outer deadline terminates the acquisition process group and
private PID namespace, including descendants. These are explicit limits, not
a cgroup-enforced aggregate resident-memory quota. Host resources and platform
policy can cause earlier failure.

Only a bounded regular-file stream is exported from the sandbox: at most
64 MiB of tar bytes, 48 MiB of file payload and 12,000 entries. The parent
validates names, rejects links and special nodes, and never invokes fetched
Python for validation. It uses the current trusted verifier, which limits the
manifest and individual catalog/text reads to 4 MiB, preflights tree count and
bytes before hashing, caps streamed reads and detects changes during checking.
Nested `.git` entries are rejected. Diagnostic capture is limited to 64 KiB.

The **16 MiB** limit applies to optional compressed release archives. It is not
the npm/Git transfer limit; acquisition has the separate bounds above. A failed
acquisition or check leaves the installed payload unchanged. Backups and stale
locks follow the recovery rules above; do not edit an install while updating.
# Animated Shorts commands

`nile-animator shorts` reads the [complete kit guide](ANIMATED-SHORTS.md);
`shorts list` and `search animated-shorts` discover its original guide/library
routes. `nile-animator animated-shorts verify --json` verifies all 71 pinned files.
Use `animated-shorts scaffold /absolute/work/film --story 02_my_short` to copy
the complete source and make an editable story outside the install. `doctor`
reports local prerequisites; `check --dry-run` describes the local gate command;
explicit `check` executes the existing project-local checker and reports its real
exit status. No command installs dependencies or runs the upstream launchers.
The helper accepts `--json`; it emits structured results and errors.

## Complete catalog and logical reference access

`theo list/read/verify/scaffold/doctor` covers all twenty complete resources.
`read theo:RESOURCE` reads its original primary guide. `references read-link BASE
TARGET` resolves a relative Markdown link; `references materialize PATH` creates
a complete fresh external tree. See [Theo](THEO-CATALOG.md) and
[packed references](PACKED-REFERENCES.md) for exact commands, write-platform limits
and inert source boundaries. None installs dependencies or runs source code.

Discover every packed original path and hash with `nile-animator list logical --all --json`.

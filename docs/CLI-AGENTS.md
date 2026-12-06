# CLI agent use

For the native `nile-animator` command, including `explain`, `list`, `style`,
`audio`, checked `update`, and optional Glow rendering, read [CLI.md](CLI.md).
Read-only browsing never runs production helpers automatically.

The root `SKILL.md` is the discoverable Nile entrypoint. If a host has no native
skill support, tell it to read the installed `SKILL.md` directly, then load only
the selected local guide or method with `scripts/reference.py`.

Use the single npx Skills CLI installation route in [INSTALL.md](INSTALL.md). The compact
method bundle is a reference library: it does not install renderers, register
MCP servers, authenticate accounts, start services, or download models. Direct
file access is sufficient to read the skill; rendering requires the target
machine's selected, separately preflighted toolchain.

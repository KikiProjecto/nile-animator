# CLI agent use

The root `SKILL.md` is the discoverable Nile entrypoint. If a host has no native
skill support, tell it to read the installed `SKILL.md` directly, then load only
the selected local guide or method with `scripts/reference.py`.

Use the compact repository root command documented in README after publication. The compact
method bundle is a reference library: it does not install renderers, register
MCP servers, authenticate accounts, start services, or download models. Direct
file access is sufficient to read the skill; rendering requires the target
machine's selected, separately preflighted toolchain.

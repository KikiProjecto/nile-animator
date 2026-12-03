# Notice

pstack by Lauren Tan, MIT License (see `LICENSE`).

Source: https://github.com/cursor/plugins/tree/792440e8a560a4a3f63748cdee70491ecd412982/pstack
Upstream version: 0.15.46

The files under `skills/` and `agents/` are copied unchanged from that commit, except
`skills/statechart/scripts/test/`: a Marketplace skill can have at most 200 files, and that test
suite alone has 377. The plugin manifest, `README.md`, `docs/`, `assets/` and `automations/` are
not included.

OpenBot publishes that plugin at commit `792440e8a560a4a3f63748cdee70491ecd412982` as the skill `pstack`, which installs
each folder of its `skills/` as the skill `pstack-<folder>`. The changes are: names of other pstack
skills in links, commands and mentions start with `pstack-`, `disable-model-invocation` is removed, the
`pstack in OpenBot` section is added to each `SKILL.md`, a skill that names a subagent gets `agents/`, links
to files outside the skills go to the upstream commit, and the index `SKILL.md` is added.

# Blender production and optional MCP integration

The December 4, 2026 integration adds 37 licensed, fixed-revision source
libraries from a 40-repository survey. The method index contains 366 canonical
source skills; 28 default production methods and the Blender workflow hub are
also included in the ordinary captured skill collection. These counts overlap
and must not be added together as unique methods or certified tools.

Start with [the production workflow](../references/nile/BLENDER_WORKFLOW.md),
[method library](../references/nile/blender-integrations/README.md),
[setup guide](../references/nile/blender-integrations/SETUP.md),
[static review](../references/nile/blender-integrations/SECURITY-REVIEW.md) and
[local acceptance record](../references/nile/blender-integrations/readiness.json).

```sh
python3 scripts/reference.py read blender
python3 scripts/reference.py read skill:blender-workflow
python3 scripts/reference.py read skill:blender-core
python3 references/nile/blender-integrations/scripts/library.py search camera
python3 references/nile/blender-integrations/scripts/library.py search rigging
python3 references/nile/blender-integrations/scripts/library.py verify
```

Use exact IDs printed by the search command to select between similarly named
methods. `library.py read FULL_ID` checks the entrypoint hash and reads its full
body. Sibling references and scripts stay beside it. The library works after
relocation and recognizes source `.gitignore`/`.gitattributes` files stored with
inert `.reference` suffixes. Installing the root `nile-animator` skill by npx or
curl includes this complete nested library; the same checksum-checked completion
step handles any `metadata.json` fixtures omitted by the Skills CLI.

The default execution path is an existing local background Blender. Optional
Blenderwright, ahujasid, bpy-dev, DCC and Scenario MCP implementations have
different schemas, authentication and account requirements. The source library
does not start or register one globally. Choose one backend per project and
follow its pinned setup and measured acceptance gates. Readiness lists the
actual runtime tests, skipped tests and untested MCP-client activation paths.

Three surveyed packs remain links because redistribution permission was not
established. Native Blender binaries, dependency environments, credentials,
models, temporary sockets and private work are excluded. Source availability,
successful runtime tests, visual proof and a finished film are separate claims.
The main narration, soundtrack, caption, render and final-container contract
still applies to every requested film.

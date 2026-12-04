# Local Blender and optional MCP setup

Start with [the workflow](../BLENDER_WORKFLOW.md) and the actual
[readiness record](readiness.json). This library installs methods; optional
server activation is a separate task. Keep one scene owner and one bridge for
each Blender process.

## Methods and ordinary background Blender

Search and read the exact methods from the installed library:

```sh
python3 blender-integrations/scripts/library.py search rigging
python3 blender-integrations/scripts/library.py read 'el4cteo--blender-skills::blender-core'
python3 blender-integrations/scripts/library.py verify
```

For a Nile workspace, preview then add the 28 default production-method links.
Existing local variants are preserved. Windows hosts without symlink permission
can read methods through the library helper instead.

```sh
python3 blender-integrations/scripts/enable_methods.py --workspace /absolute/workspace
python3 blender-integrations/scripts/enable_methods.py --workspace /absolute/workspace --apply
```

In a portable Nile Animator installation, the library is inside
`references/nile/blender-integrations/`; use that prefix or the helper's absolute
path. The outer portable entrypoint already routes to this library, so adding
hundreds of host skills separately is unnecessary.

Use an existing Blender executable and a project-specific background process:

```sh
blender --background --factory-startup --disable-autoexec --python-exit-code 1 \
  --python /absolute/project/reviewed_scene_script.py
```

Set `BLENDER_USER_CONFIG`, `BLENDER_USER_SCRIPTS` and `BLENDER_USER_DATAFILES`
to new project-local directories for acceptance tests. This separates settings;
it is not an OS sandbox. Python and `bpy` can still access the user's files.
Keep test output outside the source snapshot and leave user scenes untouched.

## Structured bridge candidate: Blenderwright

The source at the exact revision in [registry.json](registry.json) includes its
matching `addon/` and `src/blenderwright/`. Inspect both, then review dependency
resolution before installation. Do not run the upstream auto-installers or a
mutable `uvx`/`@latest` route as a side effect of installing Nile.

If the target task calls for activating it:

1. Recheck the source manifest and the target Blender version. Use the matching
   add-on/server revision. Place dependencies in a separate virtual environment
   outside `sources/`; generate and inspect a dependency lock with exact package
   versions and hashes before syncing that environment. Dependency resolution
   and download are separate from this source-only library.
2. Stage only the reviewed `addon/` in that Blender instance's isolated script
   directory, or load it explicitly in a fresh background test process. Leave
   raw Python off and automatic startup off. Do not save user preferences.
3. Use loopback and a distinct port. Set `BLENDERWRIGHT_TOKEN_FILE` to a private
   file in that instance's runtime directory; never put the token in a config
   example, log, source manifest or portable bundle. Set the same token-file
   path and `BLENDERWRIGHT_PORT` for the matching server process.
4. Inspect the server's live tool schemas in the target client. Its console
   entrypoint is `blenderwright`; `src/blenderwright/server.py` supplies `main`.
   Use the reviewed environment's executable and exact arguments in the client's
   stdio configuration. Keep the example inert until the target task selects it.
5. Test authentication rejection, raw-execution rejection, scene inspection,
   one structured edit, save/reopen and a rendered proof in a scratch scene.
   Reconcile the scene after timeouts before retrying an edit. Stop the test
   process and confirm its endpoint has closed.

`scripts/smoke_bridge.py` is Nile's bounded background acceptance harness. It
uses the captured signed socket client without installing MCP dependencies,
saves an original scratch scene and proof PNG, and stops its own process.
It therefore checks the add-on/client transport and selected structured
handlers, not a complete MCP stdio client integration:

```sh
python3 blender-integrations/scripts/smoke_bridge.py --output /absolute/new-test-folder
```

## Alternative bridges

Read [the static-review limits](SECURITY-REVIEW.md) before selecting an
alternative. For ahujasid, use `DISABLE_TELEMETRY=true` and
`BLENDER_MCP_SAFE_MODE=1`; keep remote connections and autostart off. Its socket
is unauthenticated even when MCP safe mode is on. Avoid its convenience
installers. For bpy-dev, prefer stdio and disable add-on autostart; its reviewed
HTTP options do not establish authenticated caller isolation. For Scenario,
keep hosted accounts, previews that transmit prompts, uploads and paid
generation inactive unless the current task authorizes them.

The remaining pinned bridges are selectable references with their own setup,
protocols and terms. Installing the library is not evidence that all bridges
work, and one bridge's tool names must not be reused for another.

Portable captures preserve manifest-listed source examples in folders named
`models` or `work`; these are source code/fixtures, not installed weights or
local test state. Manifest-listed public `.env.example` templates are retained
byte-for-byte as inert `.env.example.reference` files. Unlisted files, actual
credentials, runtime state and model weights retain their exclusions.

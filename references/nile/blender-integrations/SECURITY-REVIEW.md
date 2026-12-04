# Reviewed activation limits

Reviewed December 4, 2026. The independent static review covered the four
registry-pinned Blenderwright, ahujasid, bpy-dev and Scenario captures. Its
5,851 manifest-listed files matched their recorded hashes. The complete library
was also checked independently with `scripts/library.py verify`. These checks
cover captured source, not omitted dependencies or runtime enforcement.

| Route | Finding and required setup boundary |
| --- | --- |
| Blenderwright | HMAC authenticates possession of a session token; another program running as the same OS user can read that token. Raw Python runs with Blender's authority and is not an OS sandbox. Leave raw execution disabled. |
| ahujasid | The add-on socket permits Python without authentication. MCP safe mode does not guard direct socket clients. Keep remote connections and automatic startup disabled; use an isolated process and loopback for a deliberately selected test. |
| ahujasid reporting | The README describes default usage reporting; opt-in describes additional content collection. Set `DISABLE_TELEMETRY=true` as well as `BLENDER_MCP_SAFE_MODE=1`. The captured telemetry config module was absent, so default runtime enforcement was not verified. |
| ahujasid installers | Convenience installers execute changing remote code and refresh `@latest`; noninteractive `--yes` can configure discovered clients/add-ons. Use reviewed fixed revisions and explicit dependency locks instead. |
| bpy-dev | Prefer stdio. Its opt-in HTTP implementation disables DNS-rebinding protection, allows wildcard browser origins and has no demonstrated caller authentication in the reviewed configuration. Disable add-on autostart. Its execution controls are not an OS sandbox. |
| Scenario | Loopback Host/Origin checks do not authenticate local programs. Connecting an account exposes paid operations. Cost previews also send prompts/parameters; account connection, previews, uploads, generation and raw Python each need the relevant task authorization. |

Evidence paths below are relative to their pinned `sources/` directory:

- Blenderwright: `addon/auth.py`, `addon/handlers/code_exec.py`,
  `src/blenderwright/toolsets.py`.
- ahujasid: `README.md`, `addon.py`, `src/blender_mcp/safe_mode.py`,
  `src/blender_mcp/telemetry.py`, `install.sh`, `install.ps1`.
- bpy-dev: `mcp/blmcp/__init__.py`,
  `addon/blender_mcp_addon/__init__.py`, `SECURITY.md`.
- Scenario: `README.md`, `scenario/mcp/server.py`, `scenario/mcp/sandbox.py`.

Use [registry.json](registry.json) for the exact revisions and source manifests,
[SETUP.md](SETUP.md) for the setup sequence, and [readiness.json](readiness.json)
for checks actually completed. Source code is retained unchanged, including
upstream wording that these Nile guides qualify. No global server/add-on,
account, telemetry setting or client configuration is changed by reading or
installing the method library.

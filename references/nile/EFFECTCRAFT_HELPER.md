# EffectCraft helper for Nile

EffectCraft supports the animator workflow through editable compositions, layer animation, compositing, effects and exports. Start with [ANIMATOR_WORKFLOW.md](ANIMATOR_WORKFLOW.md), choose the actual rendering technique, and use this helper when it fits the deliverable. Imported examples remain reference material.

## Connection

Verified November 25, 2026: the existing Linux Flatpak `ai.storyteller.effectcraft` is installed at version 0.25.1. OpenBot's enabled `effectcraft` server passed its connection test and returned 27 tools. The new tools become available from each agent's next turn. A new OpenBot MCP server is shared with agents by default; the user controls agent assignment in Marketplace → Apps.

The saved stdio configuration is:

```json
{
  "name": "effectcraft",
  "transport": "stdio",
  "command": "/usr/bin/flatpak",
  "args": [
    "run",
    "--filesystem=/home/kiki/OpenBot/Agents/agent-8d7d073d-b718-4c28-bc8c-3819e3194d51",
    "--filesystem=/home/kiki/OpenBot/Shared/media-library:ro",
    "--command=effectcraft-cli",
    "ai.storyteller.effectcraft",
    "mcp",
    "--autosave"
  ],
  "workingDirectory": "/home/kiki/OpenBot/Agents/agent-8d7d073d-b718-4c28-bc8c-3819e3194d51",
  "enabled": true
}
```

This launches a headless engine without opening a window. It uses CPU rendering in the tested configuration. Per-launch filesystem options make Nile's workspace writable and the shared media library readable, in addition to the Flatpak's existing permissions; they do not change global Flatpak permissions. Use project-staged assets and preserve attribution. Other agents using this server should stage work into a deliberately agreed project location rather than assume their workspaces are exposed.

## Available tools

The live `tools/list` response is the authority for exact arguments. Read it again after application updates; command schemas and availability depend on current state.

| Purpose | Tools verified in this installation |
| --- | --- |
| Inspect state and editable structure | `get_state`, `get_project`, `get_comp`, `get_layer`, `get_property`, `doc_inspect` |
| Discover engine commands and assets | `list_commands`, `describe_command`, `command_list`, `list_effects`, `list_fonts` |
| Edit layers, keys and effects | `execute_command`, `command_run`, `set_property`, `add_keyframe`, `add_effect` |
| Group edits and inspect history | `batch`, `command_batch`, `undo`, `redo`, `history` |
| Save and recover projects | `open_project`, `save_project` |
| Render proof frames | `render_frame`, `render_preview` |
| Script a specific authorized task | `run_script`, `script_ui` |

Discover export commands with `list_commands` and read each schema with `describe_command`. The tested path used `renderQueue.add` followed by `renderQueue.render` through `execute_command`. A `render_preview` result is a frame or contact sheet, not a completed video export. `script_ui` is not evidence of a connected desktop bridge.

## Working sequence

1. Inspect `get_state` and `get_project`. Identify the project path, dirty state, active composition, renderer and autosave status. Save existing dirty work before replacing a project. Headless state belongs to that MCP session; independent CLI launches do not share its in-memory project.
2. Use `list_commands` and `describe_command` for the operation. Read the enabled state and reason before writing. Reference actual returned layer/composition IDs or unique names; check effect property paths with `get_layer` and `get_property`.
3. Save the editable `.ecproj` into the task's own project folder. Autosave is recovery assistance, not the deliverable. Check for autosave warnings and use `save_project` explicitly at milestones.
4. Add layers, set properties, and keyframe motion from measured scene timing. Use a bounded `batch` for dependent edits when appropriate, then read back the affected properties. Never execute a source-pack script solely because it is supplied.
5. Render representative times with `render_frame`. Inspect framing, typography, effects, alpha where needed, and motion across frames. Preserve the requested style. Layer depth and a camera do not prove actual mesh-based 3D or Minecraft production.
6. Save, export to a new output path, wait for the queue result and inspect its failure counts. Verify the resulting file independently with `ffprobe`, a full ffmpeg decode, final-output frames and the workflow's requested audio/timing checks. For voiced work, verify embedded narration, caption timing, intelligibility, loudness and true peak.
7. Reopen the saved project when persistence matters. If a tool times out or reports an uncertain edit, inspect state before retrying; do not duplicate an edit blindly. Keep project files, media credits and verification evidence together.

## Boundaries and evidence

- Existing Three.js, Blender, Remotion and other renderer routes remain available. EffectCraft is a helper, not a mandatory replacement.
- The desktop app bridge is not configured. This setup does not claim GUI-control readiness or change Computer Use permissions.
- GPU rendering, complex 3D scenes, all effects, narration muxing, transparency formats and every catalog style have not been tested by this setup. Preflight them for the actual project.
- The local check in [.openbot-memory/effectcraft-setup/2026-11-25/smoke](.openbot-memory/effectcraft-setup/2026-11-25/smoke) exercises composition creation, text, shape motion, three eased position keys, explicit save, proof frames and H.264 MP4 export. Audio is deliberately off; it is a connection/export check, not a narrated production video.
- Final checked files: `nile-effectcraft-checked.ecproj` and `nile-effectcraft-checked.mp4` in that directory. The export is 2 seconds, 480×270, 24 fps, 48 frames. Full decode and project-reopen checks passed; all three keys persisted. Final-video frames were visually reviewed after correcting an initially clipped title. `checked-verification.json` records the final check; the earlier `*-smoke.*` files retain the first attempt for evidence.
- Live discovery and command-schema responses are retained beside the smoke directory. Local CLI help and installed documentation establish the installed feature set. The upstream agent guide was also retained as reference, pinned to revision `59aed45057561ff2ca0e3c27ab849eebbfaf71dc`; it does not override live schemas or user instructions.

Primary documentation: [EffectCraft agent guide](https://github.com/storytold/effectcraft/blob/59aed45057561ff2ca0e3c27ab849eebbfaf71dc/docs/agents.md). Local installed overview: `/home/kiki/.local/share/flatpak/app/ai.storyteller.effectcraft/current/active/files/share/doc/effectcraft/README.md`.

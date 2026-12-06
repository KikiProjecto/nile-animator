# Blender methods in the compact install

For Rickstyle / GrabityMan V5, read [the bundled Rickstyle route](RICKSTYLE.md).
Its pinned source, adapted 3D kit, texture generator and scaffold/preview helper
are included exceptions to the larger source-tree exclusions below.

The compact bundle contains **366 indexed Blender method entrypoint texts** and
the 28 default Blender production skill guides within the named Nile skill
collection. Search and read them with:

```sh
python3 scripts/reference.py search blender
python3 scripts/reference.py read skill:blender-workflow
python3 scripts/reference.py read skill:blender-core
python3 scripts/reference.py read blender-method:el4cteo--blender-skills::blender-core
```

The Blender method texts retain their source repository, commit and SHA-256 in
`manifests/blender-methods.json`. Their supporting source trees, runnable helper
code, test fixtures, media, environments and Blender binary are deliberately not
in the compact install. Use the full local checkout for those files and its
checked source/runtime records.

A method guide is not an active MCP server. Blenderwright, ahujasid, bpy-dev,
DCC and Scenario have different trust boundaries, accounts and execution
controls. Do not auto-start, register or expose a bridge from a prompt. Select a
backend explicitly, keep raw code execution disabled unless separately reviewed,
and prove the selected route on the target device. The compact package has no
new MCP activation or account setup.

A local guide or small starter is not proof of 3D rendering. Verify the actual
Blender version, run a representative mesh scene, inspect a rendered proof
frame, and full-decode any finished video.

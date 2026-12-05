# Compact distribution verification

`python3 scripts/verify_compact.py` checks the installed compact file manifest,
source-skill catalog, Blender method index, hashes, links in authored package
documents and absence of unexpected files. It proves package integrity only.

It does not test a target device's GPU, fonts, codecs, renderer, audio playback,
MCP transport, credentials, external providers or complete film output. Verify
those separately for the selected project. The complete local source package has
its own broader test and source-verification suites.

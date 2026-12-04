# Verification of the December 4 Blender integration

The portable package at `~/Projects/nile-animator/` contains 504 named skills
from 497 distinct source entrypoints and the new Blender library. It preserves
the 117-entry style catalog, separate 99-style Lemo library, sixteen creative
animation/effects integrations, complete production contract and existing
installation paths. No Git contribution commands or publication were performed.

## Current checks

- All **68 package regression tests pass**. New tests cover source/hash drift,
  ambiguous method IDs, portable path safety, renamed inert templates, source
  fixtures in `work`/`models`/`smoke`, unlisted-file exclusion and refusal of
  source/destination symlinks before an unintended write.
- The live and portable Blender library checks pass for **40 surveyed
  repositories, 37 licensed bundled snapshots, 15,975 source files and 366
  canonical method entrypoints**. Three packs are link-only while redistribution
  permission remains unconfirmed. Upstream notices and per-source terms remain.
- **28 default Blender production methods** and the workflow hub are included in
  ordinary skill discovery. Existing Scenario and motion-state variants remain.
  The curated collector covers 435 entries; the complete 504-folder inventory
  governs the portable snapshot.
- On the existing Blender **5.3.0**, the pinned EL4CTEO in-Blender suite passed
  **75 tests**, with **5 GPU/UI tests explicitly skipped**. All 171 files of
  that source stayed unchanged. Test settings and generated fixtures remained
  inside a disposable working directory.
- The pinned Blenderwright add-on and signed socket client passed **15 checks**:
  wrong-token rejection, authenticated handshake, raw Python disabled before
  and after loading, structured mesh creation, measured keyframe interpolation,
  save/reopen, reverse seeking, three CPU proof renders, clean process exit and
  a closed endpoint. No persistent server or global add-on was activated.
- The copied standalone `blender-core/scripts/env_report.py` executed correctly
  from the materialized portable skill directory. Its `_bpyx.py` helper stays
  beside it. This checks a real relocated entrypoint, not merely a file lookup.
- The agent inspected rendered proof endpoints 1 and 25. The cube, moving sphere
  and changed shadow are visible. The three PNGs and editable scratch `.blend`
  are technical proofs; no completed-film, full-playback or listening claim.

See [Blender acceptance evidence](../references/nile/blender-integrations/readiness.json),
[setup](BLENDER.md) and [static activation review](../references/nile/blender-integrations/SECURITY-REVIEW.md).

## Source closure and portability

Snapshotting preserves all manifest-listed Blender source files. Public
`.env.example` templates use inert `.env.example.reference` names. Source
fixtures called `work`, `models` or `smoke` remain distinguishable from actual
runtime directories. Unlisted pinned-source files, real environment files,
weights, private archives, native runtimes and installed dependencies remain
excluded. No source scripts, accounts or installers run merely by loading a
method. The package itself contains no source symlinks.

The current source snapshot and final package seal supply exact counts and
hashes. The [machine-readable verification report](../manifests/verification.json)
records the final source/installer checks and their actual stage. It and the
package seal are excluded from their own recursive checksum calculation.

## Installation and retained renderer evidence

The README preserves both `npx skills add KikiProjecto/nile-animator` and curl
installation guides. The cached official Skills CLI can install this whole
nested library as one root skill. Its completion helper restores 457 skipped
metadata fixtures from checksum-checked content, without downloads or overwrites.
The curl installer verifies the full archive before copying and preserves
caller-relative destinations. Twelve installer fixtures remain in the package
regression suite. Use the current verification JSON for full refreshed-payload
installation results; earlier December 3 installation results describe the
previous sealed revision.

Earlier two-second Three.js H.264/AAC tone and intentionally silent Blender
H.264 technical MP4s remain unchanged under `docs/proof/`. Their recorded strict
full decode, dimensions, frame count and duration results remain historical
proof for those small paths. This integration does not relabel them as new films.

## Reproduce and interpret the checks

```sh
python3 -B -m unittest discover -s tests -v
python3 -B scripts/verify_package.py
python3 -B references/nile/blender-integrations/scripts/library.py verify
python3 -B scripts/reference.py read blender
```

Full MCP stdio/client registration, other bridge implementations, the five
skipped GPU/UI paths, native Windows/macOS execution, paid account connection,
cost previews, uploads, asset generation, human listening and universal method
certification were not performed. Remote GitHub installation URLs were not
revalidated or published by this task. Local source/archive tests do not prove
a remote unpublished URL. Read [distribution boundaries](DISTRIBUTION.md) before
sharing the independent source components under their respective terms.

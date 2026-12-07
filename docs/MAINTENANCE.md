# Compact root maintenance

The repository root is the installable distribution. Keep the complete captured
source library outside it. On the originating workstation the preserved source
folder is `~/Projects/nile-animator-full-source-20261205/`; on another device use
the full library path you deliberately acquired. Do not put a source archive,
dependencies or models inside this repository.

Build a fresh candidate from that source folder:

```sh
python3 -B /path/to/full-source/scripts/build_compact_distribution.py \
  --output /path/to/new-candidate/nile-animator
python3 -B /path/to/new-candidate/nile-animator/scripts/verify_compact.py
```

The preserved builder's packaging templates include the reviewed npx-only
entrypoint, documentation, Rickstyle source/runtime helpers and animated header.
Its `resources/animated-shorts-kit/` input retains all 71 original kit files,
including code and lockfile, plus the source manifest and user-provided provenance
notice. Its checked optional `runtime-compat/` overlay stays separate from the
71 originals; preserve both its original-file bindings and its exact bytes.
The maintained `animated_shorts.py` helper and discovery/docs templates
are copied into every candidate. The builder checks complete inventory, sizes
and hashes; a docs-only refresh must not replace the complete source resource.
Keep those packaging inputs synchronized with reviewed compact-root changes.
The builder also includes the exact shared `GRAPHICS_QUALITY.md` contract and
its portable local skill wrapper. Preserve the mandatory entrypoint links and
per-shot evidence gates; the compact verifier refuses an omitted/changed contract.
`resources/stickman-whatif-studio/` likewise preserves all six originals and
sixteen exact guide extractions, their MIT notice and both pinned inventories.
Keep `packaging/compact/scripts/stickman_whatif.py` and its route/discovery
templates together; its helper reuses the existing atomic scaffold publication.
The builder and independent compact verifier check this complete inventory and
the guide bindings. Never replace it with a docs-only import or execute setup
while refreshing the package.
Before archiving a generated candidate, overlay the current reviewed surface and
verify again. The overlay below preserves intentional removals, including retired
installer files, and does not replace unrelated reference-library content.
Do not run it against a working checkout or an unreviewed source folder.

```sh
python3 -B - /path/to/full-source /path/to/current/nile-animator \
  /path/to/new-candidate/nile-animator \
  /path/to/releases/nile-animator-compact.tar.xz <<'PY'
import importlib.util
from pathlib import Path
import shutil
import subprocess
import sys

full_source, current, candidate, archive = [Path(p).resolve() for p in sys.argv[1:]]
if current == candidate or candidate.is_relative_to(current) or (candidate / '.git').exists():
    raise SystemExit('Use a separate generated candidate, outside the current checkout')
for package in (current, candidate):
    subprocess.run([sys.executable, '-B', str(package / 'scripts/verify_compact.py')], check=True)

spec = importlib.util.spec_from_file_location(
    'compact_builder', full_source / 'scripts/build_compact_distribution.py')
builder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(builder)
for name in ['README.md', 'SKILL.md', 'AGENTS.md']:
    shutil.copyfile(current / name, candidate / name)
for name in ['docs', 'scripts', 'templates', 'resources', 'bin']:
    destination = candidate / name
    if destination.exists():
        shutil.rmtree(destination)
    shutil.copytree(current / name, destination)
shutil.copyfile(current / 'manifests/install-route.json', candidate / 'manifests/install-route.json')
# Remove only retired generated installer files in this separate candidate.
for name in ['install.sh', 'scripts/install.py']:
    (candidate / name).unlink(missing_ok=True)
builder.seal(candidate)
subprocess.run([sys.executable, '-B', str(candidate / 'scripts/verify_compact.py')], check=True)
print(builder.create_archive(candidate, archive))
PY
```

This creates the archive and checksum only after the reviewed header, assets and
documentation have been sealed together. Compare their hashes in the candidate
and extracted archive before publishing. Never reuse an earlier archive made
before this overlay step.

The builder checks source hashes, retains all indexed skill and method texts,
supporting skill Markdown, small default Blender Python scripts and licence
notices. It excludes source repository trees, media, fixtures and dependencies.
Its limits are 16 MiB compressed, 48 MiB expanded and 12,000 archive entries.
The release is smaller than the full source library; measured bytes belong in
the external verification report, not a self-referential seal.

Review the candidate and replace only a previously verified generated tree.
Preserve `.git`, user changes and previous deliveries. Do not point the builder
at a working Git checkout: its default replacement behavior is for generated
directories. The initial root conversion preserves the full source tree and
does not alter the Git index or history.

Publish the reviewed compact root through the user's normal Git workflow.
Nile has one supported installation route: `npx skills@1.10.1 add ...` in
[INSTALL.md](INSTALL.md). There is no custom release-download installer.
Archives remain optional source backups and integrity evidence; an extracted
snapshot uses the same npx local-path command. Test the CLI from a clean,
isolated project, then verify every copied payload file. A remote test before
publication proves only the already published revision. Do not stage, commit or
publish without the user's authorization.

Do not rewrite history for this fix. Ordinary full-history clones retain the
old source blobs; the checked Skills CLI uses a shallow clone. Users who need
only the skill can use the same Skills CLI route against a reviewed extracted compact snapshot.

## Maintained regression checks

Run from the preserved full source library, not the compact install:

```sh
python3 -B scripts/verify_package.py
python3 -B -m unittest discover -s tests -v
```

The maintained suite includes native CLI success/error streams, physical-copy
and enclosing-checkout guards, rollback and installation-identity cases;
bounded verifier/acquisition cases; and deterministic archive regressions.
Acquisition regressions use offline fixtures; namespace probes must not run a
live npm/Git update. Keep tests outside the compact payload. Native acquisition
currently requires Linux/Bubblewrap; Windows/macOS update behavior has not been
certified. See [CLI.md](CLI.md) for precise limits and JSON/helper contracts.

Release archives normalize gzip filename/time where applicable and tar owner,
time and modes, with sorted entries. Identical payload content and executable
bits yield identical archive bytes on the same Python/compression toolchain,
even when source mtimes and archive output names differ. This is not a
cross-toolchain compressed byte guarantee. Archives reject symlinks and special
nodes; retain launcher
executability and verify every archived regular file against the sealed source.
The 16 MiB archive cap does not describe npm/Git acquisition bandwidth.

## Complete Theo source and packed resources

Preserve resources/theo-catalog/registry.json, all sources/ and derived/ raw inputs,
METHODS.md and notices. Preserve resources/packed-library/index.json and data.xz
together. The builder independently verifies every logical file and exact guide
binding before copying the pack and removing only corresponding generated candidate
physical duplicates. All original maintained inputs remain unchanged. Update the
explicit index/registry pins only with a reviewed intentional source refresh.

Use an additive `.tar.xz` backup for this complete catalog: deterministic XZ fits
the unchanged 16 MiB cap. Existing `.tar.gz` creation remains supported and rejects
outputs over the same cap. Installation and native update still use npx Skills;
no archive extractor or acquisition mechanism changed. Keep raw files in a verified
backup before converting generated supplementary physical paths to logical storage.
See [packed access](PACKED-REFERENCES.md) for relative-link compatibility.

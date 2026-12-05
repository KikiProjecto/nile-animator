# Compact root maintenance

The repository root is the installable distribution. Keep the complete captured
source library outside it. On the originating workstation the preserved source
folder is `~/Projects/nile-animator-full-source-20261205/`; on another device use
the full library path you deliberately acquired. Do not put a source archive,
dependencies or models inside this repository.

Build a fresh candidate from that source folder:

```sh
python3 -B /path/to/full-source/scripts/build_compact_distribution.py \
  --output /path/to/new-candidate/nile-animator \
  --archive /path/to/releases/nile-animator-compact.tar.gz
python3 -B /path/to/new-candidate/nile-animator/scripts/verify_compact.py
```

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

Publish the reviewed compact root through your normal Git workflow. Then upload
the compact archive and matching sidecar to the same GitHub release using the
exact names documented in README. A same-channel checksum checks corruption;
it is not an independent signature. The default curl route follows the latest
published release. Test npx and curl on a clean target after publication.

Do not rewrite history for this fix. Ordinary full-history clones retain the
old source blobs; the checked Skills CLI uses a shallow clone. Users who need
only the skill can use the bounded release-archive installer.

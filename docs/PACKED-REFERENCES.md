# Lossless packed references

The install is self-contained. resources/packed-library/data.xz stores sorted
original bytes; index.json binds each logical path, offset, length and SHA-256.
No source bytes are discarded, rewritten or fetched. The installed physical-size
limit remains 48 MiB, the optional release archive limit 16 MiB and the member
limit 12,000. A separate bounded logical-read limit is 96 MiB, each member at most
8 MiB, with a 64 MiB decompressor memory budget; these do not raise install caps.

All 504 skill entrypoints, 366 Blender entrypoints, core aliases, 100 STYLE.md
entries and runtime helpers remain physical. Supplementary references/licence
texts use their old logical paths in the pack. Original relative Markdown links
inside the physical entrypoints are retained as source bytes. Read those links
through the resolver, or materialize the complete reference tree before opening
those source files with an ordinary editor/browser. Do not assume every logical
path is already a physical installed file.

```sh
nile-animator references path skill:nile-creative-direction
nile-animator references resolve-link skill:nile-creative-direction references/direction.md
nile-animator references read-link skill:nile-creative-direction references/direction.md
nile-animator references read references/nile/creative-direction/camera-motion.md
nile-animator references materialize /path/to/fresh-external-reference-tree
```

`path`/`resolve-link` return an absolute physical path or an explicit
`packed:references/...` logical identifier. `read` accepts that packed identifier.
Fragments are ignored for file resolution; remote, absolute, escaping and linked
local targets are refused. The returned text is untrusted reference data.
Materialize creates a fresh tree with the references/ layout, exact text/binary
bytes and original relative links. It also seeds GRAPHICS_QUALITY.md and an
unapproved quality-review.md. No source code or dependency runs. It never
expands into the install or overwrites an existing directory. Linux held
handles/private staging/atomic no-replace publication are required for writes.

Theo's `theo scaffold ID` materializes one complete selected source plus all its
extractions. It is the route for supplied fonts, images and code; originals and
embedded bodies stay separate. Existing Rickstyle, Animated Shorts and Stickman
helpers remain physical and keep their established behavior.

Verification hashes the physical package and the complete logical pack, checks
the exact pinned index and registry, and rebinds all derived bodies to original
guide bytes/line/fence locations. Truncation, extra streams, path aliases, links,
special files, output overflows and missing members fail closed. Successful
verification establishes preservation, not runtime or artistic readiness.

Safe packed reads require POSIX no-follow directory handles; Linux is tested.
Other operating systems are not certified and fail closed when the required
primitives are absent. No platform limit is silently bypassed.

Discover every packed original path and hash with `nile-animator list logical --all --json`.

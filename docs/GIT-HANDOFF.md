# User-run compact root handoff

The local root is now compact. The complete earlier tree is preserved outside
the repository at `~/Projects/nile-animator-full-source-20261205/`. Existing
`.git` metadata, index and history were preserved. Nothing was staged, committed
or published by the conversion.

Review the additions, replacements and removals first:

```sh
cd ~/Projects/nile-animator
git status --short
git diff --stat
python3 -B scripts/verify_compact.py
```

The source-tree removals are intentional: retaining those tracked files in the
current revision would keep the download large. Their full local bytes remain
in the preserved sibling folder. Stage the complete reviewed conversion so
those removals are part of the same commit:

```sh
git add -A -- .
git diff --cached --stat
git commit -m "fix: make Nile skill repository root compact"
```

Use your own normal publication workflow after reviewing. No history rewrite
is required. Upload the checked compact release archive and sidecar separately,
then test the remote commands in README. Do not add the preserved full source
folder or large archives back to this repository.

# User-run add and commit handoff

No git command was executed for this build. These commands are written for you
to review and run. They cover the complete package at
`/home/kiki/Projects/nile-animator`; live Nile changes are also captured under
`references/nile`. No push, remote creation or publication is included.

If you have not made this directory a repository, run `git init` there first.
Preserve your configured author identity. Review source-specific distribution
terms before sharing this library. The checked acceptance result applies to
the complete final tree after all three groups are added.

Captured repository ignore/attribute rules use inert `.reference` filenames.
Keep the root `.gitattributes` so source bytes and original CRLF files survive
staging and checkout. The force-add below is scoped to the inventoried reference
tree, where root development ignore patterns could otherwise omit source fixtures.
Run the verifier again after staging and before committing. Do not publish until
the third-party distribution terms have been reviewed for your intended use.

```sh
cd /home/kiki/Projects/nile-animator
python3 -B -m unittest discover -s tests -q
python3 scripts/verify_package.py
```

## 1. Complete source library, references and provenance

Includes every current named skill; Nile's production, writing, camera, 3D,
voice and soundtrack guides; the 117-entry style catalog; Lemo's 99-style library;
all 16 creative-effects source repositories plus 37 licensed Blender source libraries; exact source/runtime/asset records;
the full 60-second case study; checked technical proofs; explicit licence, dependency,
private-state and restricted-asset exclusions; and final integrity records.

```sh
git add -f -- references
git add -- manifests
git commit -m "feat: capture complete Nile animation library with creative effects and Blender method integrations" -m "Include all current skills, production and creative-direction workflows, style catalogs, pinned source references, runtime evidence and explicit distribution exclusions. Record source and package checksums for reproducible verification."
```

## 2. Portable agent skill and complete setup guides

Includes the entrypoint, optional agent metadata, direct loading and CLI
installation instructions, platform/dependency setup commands, production/audio
operating guides, all-library discovery, creative-effects and Blender setup and measured readiness,
distribution limits, verification notes, examples and this handoff.
The README includes `npx skills add KikiProjecto/nile-animator`, its checked
metadata-fixture completion step, curl installation, destination options and
the publication prerequisite.
The checked two-second technical proof shots and sampled motion strips are in
`docs/proof/`; they are not finished film deliverables.

```sh
git add -- .gitattributes .gitignore AGENTS.md README.md SKILL.md agents docs
git commit -m "feat: package Nile as a portable CLI animation skill" -m "Add progressive skill routing, platform installation commands, creative-effects integration, measured narration and caption workflows, soundtrack and final-delivery gates, capability limits and checked setup documentation."
```

## 3. Reusable projects, installation and verification helpers

Includes non-overwriting installation, relocated reference lookup, doctor,
project creation, deterministic Three.js/Blender starters, measured caption
export, checked Kokoro setup/take adapters, pinned reference staging, source
capture, package sealing, final-media validation and focused regression tests.
The refreshed snapshot refuses stale excluded assets, and verification rejects
an excluded asset even if its other file manifests pass. The regression tests
also cover relocated Markdown links when an installation path contains spaces.
Review corrections bind staged Kokoro source to packaged hashes, force telemetry
opt-out for the HyperFrames route, cap archive expansion/member counts and use
portable POSIX manifest keys on Windows. Rejected archives publish no snapshot.
The root curl installer verifies the complete archive before installation;
the Skills CLI completion helper restores only manifest-checked skipped fixtures.
Relative curl destinations resolve from the caller's directory; regression
checks confirm both directory and project installations survive staging cleanup.

```sh
git add -- install.sh scripts templates tests
git commit -m "feat: add reproducible animation starters and verification tooling" -m "Provide portable installation and reference helpers, deterministic renderer starters, measured audio-caption tools, pinned source staging and integrity checks. Bind runtime source to packaged hashes, disable HyperFrames telemetry, bound archive expansion and normalize Windows manifest keys. Test non-overwrite behavior, path safety, asset exclusions, timing validation and failure handling."
```

## Live Nile changes represented in the package

| Live change | Portable copy |
| --- | --- |
| `AGENTS.md`, `ANIMATOR_WORKFLOW.md` routing | `references/nile/NILE_AGENT_INSTRUCTIONS.md`, `ANIMATOR_WORKFLOW.md` |
| New creative-effects skill and integration guide | `references/nile/.agents/skills/creative-effects/`, `CREATIVE_EFFECTS.md` |
| Sixteen pinned captures, registry, exact runtime locks and original checks | `references/nile/creative-effects/` |
| Blender workflow, 37 pinned libraries, 366 methods and selected runtime evidence | `references/nile/BLENDER_WORKFLOW.md`, `blender-integrations/`, `.agents/skills/blender-*` |
| Refreshed skill discovery and catalog | `references/nile/scripts/collect_animator_skills.py`, `ANIMATOR_SKILLS.md`, `animator-skills.json` |

Installed dependencies remain in the live isolated environment and are not
committed as portable dependency trees. Recreate them from the supplied locks
and setup instructions. Private history, credentials, model weights, running
services and restricted standalone stock remain outside this package.

## December 4 Blender refresh

The current tree includes the Blender hub, 28 default method entrypoints and
504 total captured named skills. Read `docs/BLENDER.md` and the captured
`blender-integrations/SECURITY-REVIEW.md` before choosing an optional bridge.
The complete local source package is installed with the same documented npx or
curl route. The current verification report supersedes the older inventory;
the earlier archives remain preserved. No command above has been run by Nile.

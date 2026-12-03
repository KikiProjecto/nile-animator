# Verification of this package

Checked December 3, 2026. The package is built at `~/Projects/nile-animator/`.
No git add, commit, branch change, push or other contribution command was executed.
The complete source inventory, rather than the older discovery catalog, contains
475 named skills / 468 distinct sources, the 117-entry style catalog and the
separate 99-style Lemo library. Exact file counts, hashes and exclusions live in
the manifests and are checked by `scripts/verify_package.py`.

## Checks performed

All 58 focused unit checks passed on the final authored helpers.

- Root skill metadata passed the installed skill-creator validator.
- All 475 skill entrypoints match their manifest hashes; nested source symlinks
  were materialized into regular files. The captured source set matched the live
  Nile sources during the final drift check, with no new/missing skill names.
- Focused unit checks cover preserving existing installations/projects, dry-run
  behavior, complete copying, source tampering, path escape, forbidden runtime
  state/binaries, measured captions, invalid timings, finite and whole-frame
  durations, path relocation, pinned source staging and asset hash failures.
- A complete package installation to a new path containing spaces succeeded.
  Its relocated integrity check, original-source-path lookup, starter generation,
  and direct reference loads passed. Markdown links remain valid when the
  installed package path contains spaces.
- Read-only preflight recorded actual local tools; primary npm metadata confirmed
  Three.js 0.187.0, HyperFrames 0.10.10 and Remotion 4.0.548 on the check date.
  These are documented installation choices, not clean-platform install tests.
- Source-content scanning found no actual private-key or service-token patterns.
  Pattern hits were reviewed as public documentation/example identifiers,
  placeholder keys, or a coincidental match inside an embedded base64 image. A
  pattern scan cannot prove the absence of every possible secret; no credential
  store or account was copied.
- Case-insensitive path collisions, Windows-invalid filenames and excessively
  long relative paths were checked. Two p5 visual-test fixture directory names
  contained pipes; their portable names use `%7C`, with byte-identical file
  contents and explicit origin/path-rename records. No other invalid names or
  long relative paths remained.

## Actual renderer checks

The original Three.js starter rendered three proof frames and a 24-frame,
two-second 320×480 / 12 fps H.264 picture. Its absolute-time animation reproduced
frame zero exactly after a reverse seek. An original synthetic test tone was
added solely to test the final-media verifier. The resulting H.264/AAC technical
MP4 passed full strict decoding, exact frames/duration, non-silence, integrated
loudness (-16.01 LUFS), true peak (-12.04 dBTP) and zero start/end A/V difference.
This is a tone test, not narration, music selection or a completed production.
See [the measurement](../manifests/threejs-smoke.json),
[portable technical MP4](proof/threejs-technical-audio-smoke.mp4) and
[final-container motion samples](proof/threejs-motion-strip.png).

The Blender starter was executed using Blender 5.3.0 in a fresh background
process. The actual engine enum and node-material handling were corrected during
validation. It saved editable mesh source, rendered three proof frames and a full
24-frame, two-second 320×480 / 12 fps H.264 technical picture. Complete decoding,
dimensions, fps, frame count and duration passed. It is intentionally silent for
renderer testing and is not delivered as a finished film. See
[the measurement](../manifests/blender-smoke.json),
[portable technical MP4](proof/blender-picture-smoke.mp4) and
[final-container motion samples](proof/blender-motion-strip.png).

Both final-container strips were visually inspected by the agent. This is sampled
visual/motion review, not human listening or full continuous human playback.
Negative media checks correctly rejected missing required audio, an incorrect
60-second expectation for a two-second file, and an incorrect requested fps.

## Runtime and rights limits

Kokoro source staging was tested without installing dependencies, fetching models,
starting a service or generating new speech. Hash-mismatch and reuse behavior are
covered with local fixtures. Its new portable launch/take adapters need inference
and listening acceptance on the target runtime; earlier captured Nile speech
checks do not automatically certify these adapters on all platforms.

No new models/browsers were downloaded, paid providers called, accounts connected,
messages sent to people, cloud renders submitted, stock acquired or files
published. Existing Three.js/Playwright packages and an existing Chromium binary
were reused in a separate test project. Production film threads and earlier
deliverables were preserved.

Clean-machine Linux/macOS/Windows installation, all optional renderers/providers,
human listening, exhaustive third-party script execution and public/commercial
redistribution clearance remain unperformed. Read
[distribution boundaries](DISTRIBUTION.md) before sharing the combined source
library. Installation readiness means the skill and instructions are available;
each selected engine still needs its project-specific proof and final checks.

## Reproduce the package checks

```sh
python3 -B -m unittest discover -s tests -v
python3 scripts/verify_package.py
python3 scripts/doctor.py
```

The first two commands do not install or download anything. Tests use temporary
directories; `-B` prevents bytecode files in the sealed library.
The portable package includes these small technical MP4 proof shots, their
measurement records and reviewed PNG motion strips. The separate validation
project retains the editable smoke projects, original test-tone WAV, Blender
scene files, logs and full frame samples; this evidence is not a finished-film
deliverable.

## Sixteen-library integration checks

All sixteen source captures were checked against 8,898 original per-file hashes.
The portable snapshot applies its additional documented privacy/media/rights
exclusions; its own complete source manifest records every included byte.

The new isolated Node runtime passed seeded Rough generation, Anime.js and GSAP
forward/reverse seeks, a Zdog scene-graph update, Quarks fixed-step particle
simulation, 244 pixelfx effect imports and seeded campfire pixel motion/replay.
The embedded browser passed original p5 and Lottie drawing/reverse-seek checks,
a Sakuga manual burst step and Quarks WebGL rendering with 15 particles after 30
fixed steps. The resulting screenshot was visually inspected. See the
[readiness record](../references/nile/creative-effects/readiness.json).

p5's default module bundling failed in esbuild; the prebundled browser build
passed after waiting for its first draw. Its default translation loader emitted
missing-resource warnings; offline loading needs explicit localization review.
The installed exact toolbox dependency set returned zero vulnerabilities from
`npm audit` on the check date. This is a point-in-time registry result, not a
security guarantee. No new browser, model, paid service or full film was needed.

An additional snapshot fixture checks that a reserved font is excluded even
with study-media inclusion enabled, its original hash is inventoried and nearby
source code remains available. Native-library installation tests on clean
macOS/Windows, new full exports from every source kit, Motion Canvas's Vite runner
and Manim's optional TeX path remain unperformed.

The source refresher refuses stale excluded payload destinations, and the
integrity checker independently rejects excluded payload files. The final tests
exercise both failure paths. Top-level repository metadata is ignored by sealing,
verification and installation; a local fixture checks this without running git.
Two p5 visual-test fixture directories use encoded portable names. Their original
locations remain in source/origin manifests; restore original names on a suitable
filesystem before running that upstream screenshot comparison suite.

## Independent review corrections

Napoleon's completed portability review identified native Windows separators in
manifest keys. Staging, snapshotting, sealing and verification now use POSIX keys;
simulated Windows-path fixtures cover seal/reseal/check and Kokoro staging.
This supplements the Linux checks; it is not a native Windows installation test.

TroyHunt's completed review identified three issues corrected in the root helpers:

- Kokoro runtime verification now binds executable source files and the staged
  receipt to the packaged source manifest and pinned commit. Changing both a
  staged source file and its receipt no longer permits serving or take caching.
- `scripts/hyperframes.py` forces both telemetry opt-out variables before the
  pinned CLI starts. On Windows it runs Node's JavaScript entrypoint directly,
  preserving shell metacharacters in filenames as ordinary arguments. The live
  Nile workflow now requires the same opt-out for captured media-use helpers.
- Reference capture caps compressed size, actual gzip expansion and member count.
  It rejects unsafe archive paths and prepares accepted snapshots in temporary
  staging. Rejected archives leave no published partial source directory.

Upstream source bytes remain unchanged. Captured `.gitignore` and `.gitattributes`
files are stored as inert `.reference` files, with original paths and hashes in
the source/origin manifests. The root `.gitattributes` disables text conversion
and clean filters so contribution/archive paths can preserve source bytes. This
addresses actual ignored fixture files and a CRLF `.bat` source found during
publication preparation, without executing any Git command.

## Repository installation compatibility

The README documents `npx skills add KikiProjecto/nile-animator` and the root
curl installer. Skills CLI 1.10.0 was checked against its official source and
installed into the existing npm cache for isolated local validation. Root skill
discovery copies the nested library as one skill. Its copy filter excludes files
named `metadata.json`; the local completion helper restores all 457 source
fixtures from a sealed payload, preserving their exact captured hashes.

Twelve local archive fixtures exercise the curl installer's checked extraction,
path/link rejection, size bound, verification failure, destination preservation,
argument forwarding, caller-relative destinations and dry-run. Both relative
`--directory` and `--project` checks use the real copying helper and assert the
installed files survive temporary staging cleanup. It requires Python 3.10 or newer, downloads no
renderer/model, uses no Git command, and delegates copying to the non-overwriting
installer. Source download and actual uncompressed tar data are bounded before
extraction. Package hashes establish consistency; they do not authenticate a
compromised upstream repository. Pin a reviewed revision for reproducibility.

The official cached Skills CLI copied the complete local package into a project
path containing spaces. Completion restored exactly 457 omitted fixtures; a
second completion restored zero. The installed integrity check then passed for
all 24,121 source files, 475 skills and 24,184 sealed package files. This is a
local-source CLI test, not a test of the unpublished GitHub URL.

The GitHub repository was not publicly visible during this work. The remote
`KikiProjecto/nile-animator` npx command and raw curl URL require the user to publish
this tree first. No repository was created, committed, pushed or published here.

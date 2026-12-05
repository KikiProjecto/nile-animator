# README identity assets

The Nile wordmark uses original, hand-constructed lowercase filled paths. The
mascot is a simple grass-green hexagon with two white circular eyes. These
self-contained SVGs use CSS keyframes for six-second looping motion, with no
font requests, external images, scripts or dependencies.

Both title variants have a transparent background and solid lettering, without
an outline, border, frame or shadow. README selects deep forest lettering for
light mode and soft white lettering for dark mode with a picture element.
The grass-green mascot stays the same in both modes, centered above the title.
Every SVG stops its animation when the browser requests reduced motion.

The DejaVu licence in FONT-LICENSE.txt is retained for the supporting labels
used in the previous, locally archived assets. The current SVGs do not use a
font or contain those labels.

Keep these original assets when refreshing the compact package. If README or
asset bytes change, update their rows in manifests/compact-files.json and run
`python3 -B scripts/verify_compact.py` before committing.

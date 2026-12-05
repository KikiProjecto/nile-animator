# README identity assets

The Nile wordmark uses original, hand-constructed lowercase paths. The mascot
is a simple grass-green hexagon with two white circular eyes. The moving assets
are self-contained, silent, six-second GIF loops; neither needs a font request,
remote image service, script or additional renderer to display.

The matching `*-still.svg` files contain outlined shapes and serve readers
whose browser requests reduced motion. The icon has a transparent background.
The README centers the mascot above the animated title at the top of the page.

Small supporting labels in the title were rendered from DejaVu Sans and
DejaVu Sans Mono. Their licence is retained in `FONT-LICENSE.txt`. No font
binaries, stock images, third-party character or upstream logo are included.

Keep these original assets when refreshing the compact package. If README or
asset bytes change, update their rows in `manifests/compact-files.json` and run
`python3 -B scripts/verify_compact.py` before committing.

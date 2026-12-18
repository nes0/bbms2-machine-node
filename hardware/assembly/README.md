# Assembly and installation guides

For the volunteers who build the readers and fit them to machines. **Drafts**: each ends with a list of what to
check on the first build or installation.

| | |
|---|---|
| [`assembly.md`](assembly.md) | from a board with its surface-mount parts fitted to a tested reader in its box: loading the firmware, the through-hole parts, the leads, the lid, the deck, putting it together, testing |
| [`installation.md`](installation.md) | fitting a reader to a machine: where, fixing it, the cable entries, the lever block's wiring, closing up, testing |
| `img/` | the figures, as SVG |
| [`figures.py`](figures.py) | draws the figures: the board views, from KiCad, and the line drawings |
| [`projections.py`](projections.py) | draws the 3D views of putting it together (`img/p*.svg`), from the OpenSCAD models |

## Making HTML or PDF

The guides are Markdown with the figures as linked SVG files, so most converters take them as they are. With
[pandoc](https://pandoc.org/), from this folder:

```
pandoc assembly.md -s --toc -o assembly.html
pandoc assembly.md --toc -o assembly.pdf     # needs a LaTeX installation, and rsvg-convert for the SVGs
```

Or a Chromium-based browser can print the HTML to PDF, which keeps the figures as sharp vector drawings.

## The figures

`python3 figures.py` draws them all again, into `img/`. Run it with KiCad's Python (on Linux, the system
`python3`), because the board figures are drawn from the KiCad board itself through KiCad's `pcbnew` module: move a
part in KiCad, run the script, and the figures follow. The rest are drawn in the script, as explanations rather than
to scale, using the box and frame's sizes from [`../openscad/`](../openscad/README.md) where they matter.

One style throughout: black lines, grey for what's there but not the point, and one highlight colour (orange,
`ACC` at the top of the script) for what the step is about.

## The 3D views

`uv run projections.py` draws the assembly steps' 3D views (`img/p1-sounder.svg` to `img/p9-into-box.svg`) from the
OpenSCAD models, as line drawings with the hidden lines taken out. It exports each part with `openscad-nightly` (or
`$OPENSCAD`), keeping the meshes in `../openscad/out/meshes/` until a `.scad` file changes. Then, for each view, it
draws the parts into a depth buffer, finds the edges worth drawing (creases, outlines and open edges), and keeps the
parts of each edge that nothing is in front of. The highlighted parts' pale fill is traced from the same buffer. So
the result is vectors, in the same style as the other figures. Each step is a function near the end of the script:
which parts, where each is lifted to, which are highlighted, the wires drawn in, and the labels and arrows.

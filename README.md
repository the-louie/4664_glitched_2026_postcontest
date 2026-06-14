# Combo — the grand demo

Cycles through every effect, ~8 seconds each, forever:

`plasma → fire → parallax stars → matrix rain → raster bars → wireframe cube → solid cube`

Each effect module exposes `main(run_secs=...)` which runs for that long, cleans
up, and returns, so `combo.main()` just calls them back to back (with a
`gc.collect()` between each).

## Files

- `combo.py` — the cycler: `main(seconds=8)`.
- `main.py` — boot entry point.

## Deploying

The combo needs **all** the effect modules present on the device alongside the
shared `neomatrix.py` / `config.py` (these all live flat on the board's
filesystem):

```
neomatrix.py  config.py
plasma.py  fire.py  parallax.py  matrixrain.py  rasterbars.py  cube.py  solidcube.py
combo.py  main.py
```

Upload them with `../devtool.py put <file>` and reset; `main.py` boots straight
into the cycling demo.

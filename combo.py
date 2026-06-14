# Grand combo demo: cycles through every effect, ~8 seconds each, forever.
#
# Each effect module exposes main(run_secs=...) which runs for that long, cleans
# up, and returns -- so this just calls them back to back. gc.collect() between
# effects keeps the heap tidy across the (repeated) NeoPixel allocations.
#
# Requires all the effect modules to be present on the device alongside the shared
# neomatrix.py / config.py:
#   plasma, fire, parallax, matrixrain, rasterbars, cube, solidcube

import gc

import plasma
import fire
import parallax
import matrixrain
import rasterbars
import cube
import solidcube

EFFECTS = (
    ("plasma", plasma.main),
    ("fire", fire.main),
    ("parallax stars", parallax.main),
    ("matrix rain", matrixrain.main),
    ("raster bars", rasterbars.main),
    ("wireframe cube", cube.main),
    ("solid cube", solidcube.main),
)


def main(seconds=8):
    while True:
        for name, run in EFFECTS:
            print("combo: ->", name)
            try:
                run(run_secs=seconds)
            except Exception as e:                 # keep the show going on a glitch
                print("combo: %s failed: %r" % (name, e))
            gc.collect()


if __name__ == "__main__":
    main()

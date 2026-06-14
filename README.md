# 8x8 LED Matrix — Demo Combo

A self-contained demoscene-style light show for an **8x8 WS2812B RGB LED matrix**
driven by a **TENSTAR ESP32-C3 SuperMini** in MicroPython. It cycles through seven
classic effects, ~8 seconds each, forever.

```
plasma → fire → parallax stars → matrix rain → raster bars → wireframe cube → solid cube
```

- **plasma** — summed sines through a cycling rainbow palette
- **fire** — heat buffer rising from a hot base through a fire gradient
- **parallax stars** — three depth layers scrolling at different speeds/brightness
- **matrix rain** — falling green columns with bright heads and fading tails
- **raster bars** — C64/Amiga copper bars sweeping in sine, additively blended
- **wireframe cube** — depth-shaded rotating cube (Bresenham edges)
- **solid cube** — filled rotating cube, RGBCMY faces, back-face culled

## Hardware

| | |
|---|---|
| MCU | TENSTAR ESP32-C3 SuperMini (RISC-V, MicroPython) |
| Display | 8x8 WS2812B ("NeoPixel") matrix, serpentine wiring |
| Matrix DIN | GPIO10 (≈330–470Ω series resistor) |
| Matrix 5V / GND | external 5V supply recommended, common ground |

Panel orientation and brightness live in `config.py` (`SERPENTINE`, `FLIP_X/Y`,
`BRIGHTNESS`). Full white on 64 LEDs is ~3.8 A, so brightness is capped in
software — power the matrix from an external 5V supply for anything bright.

## Files

Everything needed to run the demo is in this repo (all flat, as MicroPython wants
them on the board):

- `combo.py` — the cycler: `main(seconds=8)`
- `main.py` — boot entry point (`import combo; combo.main()`)
- effect modules: `plasma.py`, `fire.py`, `parallax.py`, `matrixrain.py`,
  `rasterbars.py`, `cube.py`, `solidcube.py`
- `neomatrix.py` — 8x8 WS2812B driver (logical-coordinate `set`/`clear`/`show`)
- `config.py` — pins, brightness, panel orientation

Each effect module also runs standalone (`<module>.main()`), and accepts
`main(run_secs=N)` for a bounded run.

## Flashing

```sh
pip install mpremote esptool
# 1. Flash MicroPython (board in download mode: hold BOOT, tap RESET, release BOOT)
esptool.py --chip esp32c3 --port <PORT> erase_flash
esptool.py --chip esp32c3 --port <PORT> write_flash 0x0 ESP32_GENERIC_C3-*.bin
# 2. Upload the whole demo
mpremote connect <PORT> fs cp *.py :
# 3. Reset — it boots straight into the cycling demo
mpremote connect <PORT> reset
```

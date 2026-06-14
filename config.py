# config.py — shared hardware settings for the ESP32-C3 + 8x8 RGB matrix builds.
#
# This is the canonical, workspace-level hardware config. Projects import it for
# pins, panel orientation, and brightness. App-specific tunables (e.g. a shake
# threshold) belong in the individual project, not here.

# --- LED matrix wiring ---
DATA_PIN = 10          # matrix DIN -> GPIO10 (avoid strapping pins 2 / 8 / 9)
MATRIX_WIDTH = 8
MATRIX_HEIGHT = 8

# Panel orientation for this build
SERPENTINE = True
FLIP_X = False
FLIP_Y = True

# --- Brightness ---
# 0.0-1.0. Keep low: full white on 64 LEDs is ~3.8A. Power the matrix from
# external 5V if it browns out USB.
BRIGHTNESS = 0.15

# --- Accelerometer (GY-86 / MPU6050 over I2C) ---
# Only used by projects that need motion input (e.g. 8ball). Harmless otherwise.
I2C_SDA = 4            # GY-86 SDA -> GPIO4
I2C_SCL = 5            # GY-86 SCL -> GPIO5
I2C_FREQ = 400000
MPU6050_ADDR = 0x68    # 0x69 if AD0 is pulled high

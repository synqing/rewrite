# K1.Lightwave - Quick Start Guide

## Installation (One-Time Setup)

1. **Install PlatformIO:**
   ```bash
   pip install platformio
   ```

2. **Verify installation:**
   ```bash
   pio --version
   ```

## Building & Uploading

### Find Your USB Port
```bash
pio device list
```
Look for entry like: `/dev/cu.usbmodem1101` or `/dev/ttyUSB0`

### Build and Upload SPH0645 Hardware
```bash
# Build
pio run -e esp32-s3-sph0645

# Upload (replace PORT with your actual port)
pio run -e esp32-s3-sph0645 --target upload --upload-port /dev/cu.usbmodem1101
```

### Watch Serial Output
```bash
pio device monitor --port /dev/cu.usbmodem1101 --baud 115200
```

## Serial Commands

Once connected via serial console, try these commands:

```
V                    # Show firmware version
PERF                # Performance report
PERF SWEEP          # Frequency sweep test
MODE 0              # Switch to GDFT mode
MODE 1              # Switch to Chromagram
MODE 2              # Switch to Bloom
MODE 3              # Switch to VU Dot
BRIGHT 200          # Set brightness (0-255)
PHOTONS 0.8         # Set intensity (0-1.0)
```

## Wiring Reference

### SPH0645 Microphone Connections
| Pin Name | GPIO | ESP32-S3 |
|----------|------|----------|
| LRCLK    | 12   | GPIO 12  |
| DOUT     | 13   | GPIO 13  |
| BCLK     | 14   | GPIO 14  |

### LED Connections
| Channel | GPIO | Connector |
|---------|------|-----------|
| Primary | 4    | GPIO 4    |
| Secondary | 5  | GPIO 5    |

## Troubleshooting Quick Fixes

**Device not uploading?**
```bash
# Reset device manually (press RST button twice quickly)
# Then try upload again
pio run -e esp32-s3-sph0645 --target upload --upload-port /dev/cu.usbmodem1101
```

**Serial monitor not showing output?**
```bash
# Check baud rate is 115200
# Verify device is not in upload mode
# Try: pio device monitor --port /dev/cu.usbmodem1101 --baud 115200
```

**No audio detection?**
```bash
# Connect to serial console at 115200 baud
# Type: PERF
# Look for "FREQ_SPECTRUM" output
# If nothing appears, check SPH0645 wiring
```

**LEDs not lighting?**
```bash
# Check GPIO 4 and 5 connections
# Verify power supply (5V for WS2812)
# Try typing "BRIGHT 100" in serial console
```

## File Structure

```
K1.Lightwave/
├── platformio.ini        ← Build configuration (2 variants)
├── BUILD_INFO.md         ← Full documentation
├── QUICK_START.md        ← This file
├── src/
│   ├── main.cpp          ← Entry point
│   ├── constants.h       ← GPIO pins & config
│   ├── i2s_audio.h       ← Microphone code
│   ├── led_utilities.h   ← LED effects
│   └── [36+ other files] ← Supporting code
└── data/                 ← Configuration storage
```

## Common Tasks

### Change LED Brightness at Runtime
Serial console:
```
BRIGHT 255   # Maximum brightness
BRIGHT 128   # Half brightness
BRIGHT 64    # Quarter brightness
```

### Switch Lightshow Modes
```
MODE 0   # GDFT (Frequency bars)
MODE 1   # Chromagram (Color per frequency)
MODE 2   # Bloom (Smooth waves)
MODE 3   # VU Dot (Dance meter)
MODE 4   # Kaleidoscope (Perlin noise)
MODE 5   # Quantum Collapse (Advanced)
MODE 6   # Waveform (Raw audio)
```

### View System Health
```
PERF         # Quick performance snapshot
PERF STRESS  # Run 60-second stress test
PERF RESET   # Reset metrics
```

## Performance Targets

- **Frame Rate**: 120+ FPS
- **Audio Latency**: ~8ms (128 samples @ 16kHz)
- **Memory**: 35% RAM, 5% Flash used
- **Power**: ~500mA typical (with LEDs active)

## Next Steps

1. **Build the firmware** with `pio run -e esp32-s3-sph0645`
2. **Upload to device** using the upload command above
3. **Monitor serial output** to see it running
4. **Test audio** by playing music near SPH0645 mic
5. **Adjust brightness/color** via serial commands

## Support Files

- `BUILD_INFO.md` - Detailed documentation
- `README.md` - Original project notes
- `platformio.ini` - Build configuration (2 hardware variants)

## Quick Build Matrix

| Variant | Command | GPIO (Mic) | GPIO (LED) |
|---------|---------|-----------|-----------|
| **SPH0645** (Recommended) | `pio run -e esp32-s3-sph0645` | 12,13,14 | 4,5 |
| Default S3 | `pio run -e esp32-s3-16mb` | 4,10,16 | 11,12 |

---

**Everything is pre-configured and ready to go!** 🚀

Just plug in USB, run the build/upload command, and your device is ready to light up with audio!

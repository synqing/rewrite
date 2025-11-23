# K1.Lightwave - Production Build

## Overview
Self-contained LightwaveOS build for ESP32-S3 with SPH0645 MEMS microphone.

**Status**: ✅ Production Ready
**Golden Commit**: b3aef13c5f620e13a82bf6b3050f010ff16cc2e3
**Build Date**: November 23, 2024

## Hardware Configuration

### Microphone (SPH0645 MEMS)
- **LRCLK** → GPIO 12 (Left/Right Clock)
- **DOUT** → GPIO 13 (Data Output)
- **BCLK** → GPIO 14 (Bit Clock)

### LED Outputs
- **Primary LED Strip** → GPIO 4 (WS2812)
- **Secondary LED Strip** → GPIO 5 (WS2812)

### System
- **Board**: ESP32-S3-DevKitC-1
- **Flash**: 16MB
- **RAM**: 327.68 KB
- **Filesystem**: LittleFS

## Building the Firmware

### Prerequisites
- PlatformIO CLI installed
- USB cable connected to ESP32-S3

### Build Commands

**Build for SPH0645 hardware:**
```bash
pio run -e esp32-s3-sph0645
```

**Build for default S3 hardware:**
```bash
pio run -e esp32-s3-16mb
```

**Upload to device:**
```bash
pio run -e esp32-s3-sph0645 --target upload --upload-port /dev/cu.usbmodem1101
```

Replace `/dev/cu.usbmodem1101` with your actual USB port.

## Features

### Audio Processing
- Real-time I2S audio capture from SPH0645
- 96-bin Goertzel Discrete Fourier Transform (GDFT)
- Noise calibration and DC offset removal
- 16kHz sample rate, 128 samples per chunk (8ms latency)

### Lighting Modes
- **GDFT**: Frequency-based LED response
- **Chromagram**: Color per frequency band
- **Bloom**: Smooth audio-reactive bloom effect
- **VU Dot**: Dance-y VU meter
- **Kaleidoscope**: Perlin noise with color modulation
- **Quantum Collapse**: Advanced visual mode
- **Waveform**: Raw audio waveform visualization

### System Features
- Temporal dithering for smooth color gradients
- Dual-channel LED support (primary + secondary strips)
- ESP-NOW P2P synchronization
- Performance monitoring and diagnostics
- USB CDC serial communication
- LittleFS configuration storage

## File Structure

```
K1.Lightwave/
├── platformio.ini          # Build configuration
├── BUILD_INFO.md          # This file
├── README.md              # Original project README
├── src/
│   ├── main.cpp           # Main firmware entry point
│   ├── constants.h        # GPIO and system constants
│   ├── globals.h          # Global variables
│   ├── i2s_audio.h        # Audio capture (SPH0645)
│   ├── GDFT.h             # Frequency analysis
│   ├── led_utilities.h    # LED control and effects
│   ├── lightshow_modes.h  # All visualization modes
│   ├── system.h           # System management
│   ├── serial_menu.h      # CLI interface
│   ├── bridge_fs.h        # Filesystem operations
│   ├── p2p.h              # ESP-NOW communication
│   ├── noise_cal.h        # Noise calibration
│   ├── usb_serial_config.h # Serial port configuration
│   ├── debug/
│   │   ├── performance_monitor.h   # Performance tracking
│   │   └── performance_monitor.cpp # Performance implementation
│   └── [other headers]    # Audio processing, utilities, etc.
└── data/                  # Configuration storage (LittleFS)
```

## Serial Console

Connect via serial at **115200 baud** to interact with the device.

### Available Commands
- `V` - Show firmware version
- `PERF` - Performance report
- `PERF SWEEP` - Frequency sweep test
- `PERF STRESS` - 60-second stress test
- `MODE <n>` - Change lightshow mode
- `BRIGHT <0-255>` - Set LED brightness
- `PHOTONS <0-1.0>` - Set intensity
- `CHROMA <0-1.0>` - Set color saturation
- `MOOD <0-1.0>` - Set mood/warmth

## Build Variants

### SPH0645 Hardware (Recommended)
```bash
pio run -e esp32-s3-sph0645
```
- **GPIO**: LRCLK=12, DOUT=13, BCLK=14, LEDs=4,5
- **Status**: ✅ Production tested

### Default S3 Hardware
```bash
pio run -e esp32-s3-16mb
```
- **GPIO**: LRCLK=4, DOUT=10, BCLK=16, LEDs=11,12
- **Status**: ✅ Reference implementation

## Troubleshooting

### Device Not Found
Check USB connection and port:
```bash
pio device list
```

### Audio Not Detected
1. Verify SPH0645 connections (GPIO 12, 13, 14)
2. Check I2S initialization in serial console
3. Run `PERF` command to see audio metrics

### LED Not Responding
1. Verify GPIO 4 and 5 connections
2. Check LED type configuration in constants.h
3. Ensure power supply has sufficient current (~100mA per 30 LEDs)

## Performance Metrics

**Memory Usage** (SPH0645 build):
- RAM: 114,992 bytes / 327,680 bytes (35.1%)
- Flash: 844,689 bytes / 15,728,640 bytes (5.4%)

**Target Performance**:
- Frame Rate: 120+ FPS
- Audio Latency: ~8ms
- CPU Usage: <50% per core

## Configuration

### Changing GPIO Pins
Edit `src/constants.h`:
- Add a new `#ifdef YOUR_HARDWARE_NAME` section
- Define pins: `I2S_BCLK_PIN`, `I2S_LRCLK_PIN`, `I2S_DIN_PIN`, `LED_DATA_PIN`, `LED_CLOCK_PIN`
- Update `platformio.ini` with new environment

### Adjusting Audio Parameters
Edit `src/constants.h`:
- `DEFAULT_SAMPLE_RATE`: Audio sample rate (Hz)
- `NUM_FREQS`: Number of frequency bins (96 is optimal)
- `SAMPLES_PER_CHUNK`: Samples per processing cycle

## Dependencies

All dependencies are managed by PlatformIO:
- **FastLED** - LED control and effects
- **ArduinoJson** - JSON configuration
- **FixedPoints** - Fixed-point math for precision
- **Arduino Framework** - ESP32 core library
- **ESP-IDF** - Espressif IoT Development Framework

## Development Notes

- Build is optimized for release (minimal debug overhead)
- All functionality tested on physical hardware
- Performance monitoring enabled for real-time diagnostics
- No experimental features - production-ready code only

## License

See LICENSE file in original LightwaveOS repository.

## Support

For issues or questions:
1. Check serial console output for error messages
2. Run `PERF` command to see system health
3. Review BUILD_INFO.md troubleshooting section
4. Check GPIO connections against this document

---

**Ready to deploy!** 🚀

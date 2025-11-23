# SensoryBridge Firmware

Firmware for the SensoryBridge ESP32-S3 based audio-reactive LED controller.

## Features

- USB CDC serial communication for debugging and control
- Audio-reactive LED effects
- Dual-core processing for smooth performance
- Flexible configuration system
- OTA (Over-The-Air) updates support

## Prerequisites

- PlatformIO Core or PlatformIO IDE
- Python 3.7 or higher
- ESP32-S3 development board
- USB cable for programming and debugging

## Installation

1. Clone this repository:
   ```bash
   git clone https://github.com/yourusername/sensorybridge-firmware.git
   cd sensorybridge-firmware
   ```

2. Install PlatformIO:
   ```bash
   pip install -U platformio
   ```

3. Install required Python packages:
   ```bash
   pip install -r requirements.txt
   ```

## Building and Flashing

### Debug Build
```bash
pio run -e esp32-s3-devkitc-1-debug -t upload
```

### Release Build
```bash
pio run -e esp32-s3-devkitc-1-release -t upload
```

### Monitor Serial Output
```bash
pio device monitor -p /dev/ttyACM0 -b 115200
```

## Project Structure

```
sensorybridge-firmware/
├── include/               # Header files
│   ├── config.h           # Configuration settings
│   ├── usb_cdc_config.h   # USB CDC configuration
│   └── ...
├── lib/                  # External libraries
├── src/                   # Source files
│   ├── main.cpp           # Main application
│   ├── usb_cdc_config.cpp # USB CDC implementation
│   └── ...
├── test/                 # Unit tests
├── platformio.ini         # PlatformIO project configuration
├── platformio_override.ini # PlatformIO overrides
├── build_flags.ini        # Build flags
├── sdkconfig.defaults     # Default SDK configuration
├── partitions.csv         # Partition table
└── README.md              # This file
```

## Configuration

### USB CDC Settings

USB CDC (Communications Device Class) is configured in `platformio_override.ini` and `build_flags.ini`.

Key settings:
- USB CDC buffer sizes: 512 bytes (RX/TX)
- USB CDC ring buffer size: 1024 bytes
- Task stack sizes: 4096 bytes
- Task priorities: 5 (above normal)

### Memory Configuration

Memory settings are configured in `partitions.csv` and `sdkconfig.defaults`.

## Debugging

### Enabling Debug Output

Set the following build flags in `platformio.ini` or `build_flags.ini`:

```ini
build_flags =
    -D CORE_DEBUG_LEVEL=5
    -D LOG_LOCAL_LEVEL=5
```

### Using the Serial Monitor

```bash
pio device monitor -p /dev/ttyACM0 -b 115200
```

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- ESP-IDF and Arduino for the ESP32-S3 support
- PlatformIO for the build system
- All contributors and open-source projects used

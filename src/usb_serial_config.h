#ifndef USB_SERIAL_CONFIG_H
#define USB_SERIAL_CONFIG_H

// USBSerial Configuration
// This header provides a unified USBSerial that works with both
// CDC-on-boot (uses Serial) and non-CDC (uses HWCDC) configurations

// IMPORTANT: Arduino.h must be included before this header
// to ensure Serial is available when ARDUINO_USB_CDC_ON_BOOT=1

#ifdef ARDUINO_ESP32S3_DEV
  #include <HWCDC.h>
#endif

// USBSerial is provided by the Arduino framework
// When ARDUINO_USB_CDC_ON_BOOT=1: USBSerial is an alias for Serial
// When ARDUINO_USB_CDC_ON_BOOT=0: USBSerial is defined as HWCDC by the framework
// No additional definitions needed - just use USBSerial directly

#endif // USB_SERIAL_CONFIG_H
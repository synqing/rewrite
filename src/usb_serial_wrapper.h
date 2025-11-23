#ifndef USB_SERIAL_WRAPPER_H
#define USB_SERIAL_WRAPPER_H

#include <cstdarg>
#include <cstdio>

// Forward declarations to avoid needing Arduino.h here
class HardwareSerial;
class HWCDC;

// Complete USBSerial wrapper that handles both Serial and HWCDC transparently
// Uses template/inline methods to defer resolution until after Serial is available
class USBSerialWrapper {
public:
  // Initialize the serial port
  void begin(unsigned long baud) {
    #if ARDUINO_USB_CDC_ON_BOOT
      Serial.begin(baud);
    #else
      // HWCDC doesn't need begin() - it auto-initializes
      (void)baud; // Suppress unused warning
    #endif
  }

  // Boolean conversion for connection checks
  operator bool() {
    #if ARDUINO_USB_CDC_ON_BOOT
      return Serial;
    #else
      return true; // HWCDC is always "connected"
    #endif
  }

  // Input methods
  int available() {
    #if ARDUINO_USB_CDC_ON_BOOT
      return Serial.available();
    #else
      return USBSerial_hwcdc.available();
    #endif
  }

  int read() {
    #if ARDUINO_USB_CDC_ON_BOOT
      return Serial.read();
    #else
      return USBSerial_hwcdc.read();
    #endif
  }

  // Basic output methods
  size_t write(uint8_t b) {
    #if ARDUINO_USB_CDC_ON_BOOT
      return Serial.write(b);
    #else
      return USBSerial_hwcdc.write(b);
    #endif
  }

  size_t write(const uint8_t *buffer, size_t size) {
    #if ARDUINO_USB_CDC_ON_BOOT
      return Serial.write(buffer, size);
    #else
      return USBSerial_hwcdc.write(buffer, size);
    #endif
  }

  void flush() {
    #if ARDUINO_USB_CDC_ON_BOOT
      Serial.flush();
    #else
      USBSerial_hwcdc.flush();
    #endif
  }

  // Print methods for various types
  size_t print(const char str[]) {
    #if ARDUINO_USB_CDC_ON_BOOT
      return Serial.print(str);
    #else
      return USBSerial_hwcdc.print(str);
    #endif
  }

  size_t print(char c) {
    #if ARDUINO_USB_CDC_ON_BOOT
      return Serial.print(c);
    #else
      return USBSerial_hwcdc.print(c);
    #endif
  }

  size_t print(int n, int base = DEC) {
    #if ARDUINO_USB_CDC_ON_BOOT
      return Serial.print(n, base);
    #else
      return USBSerial_hwcdc.print(n, base);
    #endif
  }

  size_t print(unsigned int n, int base = DEC) {
    #if ARDUINO_USB_CDC_ON_BOOT
      return Serial.print(n, base);
    #else
      return USBSerial_hwcdc.print(n, base);
    #endif
  }

  size_t print(long n, int base = DEC) {
    #if ARDUINO_USB_CDC_ON_BOOT
      return Serial.print(n, base);
    #else
      return USBSerial_hwcdc.print(n, base);
    #endif
  }

  size_t print(unsigned long n, int base = DEC) {
    #if ARDUINO_USB_CDC_ON_BOOT
      return Serial.print(n, base);
    #else
      return USBSerial_hwcdc.print(n, base);
    #endif
  }

  size_t print(double n, int digits = 2) {
    #if ARDUINO_USB_CDC_ON_BOOT
      return Serial.print(n, digits);
    #else
      return USBSerial_hwcdc.print(n, digits);
    #endif
  }

  size_t print(float n, int digits = 2) {
    #if ARDUINO_USB_CDC_ON_BOOT
      return Serial.print(n, digits);
    #else
      return USBSerial_hwcdc.print(n, digits);
    #endif
  }

  // Println methods
  size_t println(void) {
    #if ARDUINO_USB_CDC_ON_BOOT
      return Serial.println();
    #else
      return USBSerial_hwcdc.println();
    #endif
  }

  size_t println(const char str[]) {
    #if ARDUINO_USB_CDC_ON_BOOT
      return Serial.println(str);
    #else
      return USBSerial_hwcdc.println(str);
    #endif
  }

  size_t println(char c) {
    #if ARDUINO_USB_CDC_ON_BOOT
      return Serial.println(c);
    #else
      return USBSerial_hwcdc.println(c);
    #endif
  }

  size_t println(int n, int base = DEC) {
    #if ARDUINO_USB_CDC_ON_BOOT
      return Serial.println(n, base);
    #else
      return USBSerial_hwcdc.println(n, base);
    #endif
  }

  size_t println(unsigned int n, int base = DEC) {
    #if ARDUINO_USB_CDC_ON_BOOT
      return Serial.println(n, base);
    #else
      return USBSerial_hwcdc.println(n, base);
    #endif
  }

  size_t println(long n, int base = DEC) {
    #if ARDUINO_USB_CDC_ON_BOOT
      return Serial.println(n, base);
    #else
      return USBSerial_hwcdc.println(n, base);
    #endif
  }

  size_t println(unsigned long n, int base = DEC) {
    #if ARDUINO_USB_CDC_ON_BOOT
      return Serial.println(n, base);
    #else
      return USBSerial_hwcdc.println(n, base);
    #endif
  }

  size_t println(double n, int digits = 2) {
    #if ARDUINO_USB_CDC_ON_BOOT
      return Serial.println(n, digits);
    #else
      return USBSerial_hwcdc.println(n, digits);
    #endif
  }

  size_t println(float n, int digits = 2) {
    #if ARDUINO_USB_CDC_ON_BOOT
      return Serial.println(n, digits);
    #else
      return USBSerial_hwcdc.println(n, digits);
    #endif
  }

  // Printf implementation
  int printf(const char* format, ...) {
    char buffer[256];
    va_list args;
    va_start(args, format);
    int len = vsnprintf(buffer, sizeof(buffer), format, args);
    va_end(args);

    if (len > 0) {
      return write((const uint8_t*)buffer, len);
    }
    return 0;
  }

#if !ARDUINO_USB_CDC_ON_BOOT
  // HWCDC instance for non-CDC builds
  HWCDC USBSerial_hwcdc;
#endif
};

// Global USBSerial instance
extern USBSerialWrapper USBSerial;

#endif // USB_SERIAL_WRAPPER_H
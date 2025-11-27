#!/usr/bin/env python3
import serial
import time

PORT = "/dev/cu.usbmodem21401"
BAUD = 500000

print(f"Connecting to {PORT}...")
ser = serial.Serial(PORT, BAUD, timeout=1)

# Wait for device to finish booting
print("Waiting for device to boot...")
time.sleep(3)

# Flush all boot messages
ser.reset_input_buffer()

# Test audio_log directly
print("\nTesting 'audio_log' command:")
ser.write(b'audio_log\n')
time.sleep(0.5)

# Read all output
count = 0
while True:
    if ser.in_waiting:
        line = ser.readline().decode('utf-8', errors='ignore').strip()
        if line:
            print(f"  {line}")
            count += 1
            if count > 30:
                break
    else:
        time.sleep(0.1)
        if not ser.in_waiting:
            break

# Now test stop
print("\nSending 'stop' command:")
ser.write(b'stop\n')
time.sleep(0.3)
while ser.in_waiting:
    print(f"  {ser.readline().decode('utf-8', errors='ignore').strip()}")

ser.close()
print("\nDone.")

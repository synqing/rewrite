#!/usr/bin/env python3
"""
Capture audio_log data from K1 Lightwave device.
Usage: python3 capture_audio_log.py [duration_seconds] [output_file]
"""

import serial
import time
import sys

PORT = "/dev/cu.usbmodem21401"
BAUD = 500000
DURATION = int(sys.argv[1]) if len(sys.argv) > 1 else 15
OUTPUT = sys.argv[2] if len(sys.argv) > 2 else "test_data.csv"

print(f"Connecting to {PORT} at {BAUD} baud...")
ser = serial.Serial(PORT, BAUD, timeout=1)

# Wait for device to boot (connecting triggers reboot)
print("Waiting for device to boot (3 seconds)...")
time.sleep(3)

# Flush boot messages
ser.reset_input_buffer()

# Send audio_log command
print("Sending 'audio_log' command...")
ser.write(b'audio_log\n')
time.sleep(0.3)

# Capture data
print(f"Capturing data for {DURATION} seconds...")
lines = []
start = time.time()

while time.time() - start < DURATION:
    if ser.in_waiting:
        line = ser.readline().decode('utf-8', errors='ignore').strip()
        # Check if it looks like CSV data (starts with a number, has commas)
        if line and line[0].isdigit() and ',' in line and line.count(',') >= 9:
            lines.append(line)
            if len(lines) % 200 == 0:
                print(f"  Captured {len(lines)} samples...")

# Send stop command
print("Sending 'stop' command...")
ser.write(b'stop\n')
time.sleep(0.2)
ser.close()

print(f"\nCaptured {len(lines)} samples")

if lines:
    # Write to file with header
    print(f"Writing to {OUTPUT}...")
    with open(OUTPUT, 'w') as f:
        f.write("timestamp_ms,raw_peak,waveform_val,peak_scaled,rms,vu_level,vu_floor,vu_ceiling,wf_floor,wf_ceiling,silence\n")
        for line in lines:
            f.write(line + '\n')
    print(f"Done! Saved {len(lines)} samples to {OUTPUT}")
else:
    print("ERROR: No data captured!")

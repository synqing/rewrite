# K1 Lightwave - Agent Context Brief

**Use this document to bootstrap AI agents working on the visualization system.**

---

## System Summary

K1 Lightwave is an **ESP32-S3 music visualization system** that:
1. Captures audio via I2S microphone at 16kHz
2. Analyzes 96 frequency bins using Goertzel algorithm
3. Renders 8 visualization modes to 160 WS2812B LEDs at 120+ FPS

---

## Architecture at a Glance

```
CORE 0 (Audio)              CORE 1 (LED)
─────────────────           ─────────────────
I2S → GDFT → spectrogram → Mode → Effects → FastLED
              ↓
         chromagram
              ↓
         audio_vu_level
```

---

## Key Files

| Task | File | Lines |
|------|------|-------|
| **Modify visualization modes** | `src/lightshow_modes.h` | 1-1506 |
| **Color/effect utilities** | `src/led_utilities.h` | 1-1867 |
| **Audio processing** | `src/GDFT.h` | 1-354 |
| **Global state/buffers** | `src/globals.h` | 1-485 |
| **Hardware config** | `src/constants.h` | 1-294 |
| **Main loop** | `src/main.cpp` | 1-599 |

---

## Data Available to Modes

### Frequency Data (use these!)
```cpp
spectrogram_smooth[96]   // Frequency magnitudes, 0.0-1.0 per bin
                         // [0]=55Hz(bass) ... [95]=13kHz(treble)

chromagram_smooth[12]    // Musical notes C-B, 0.0-1.0 each
                         // [0]=C, [1]=C#, ... [11]=B
```

### Volume/Energy
```cpp
audio_vu_level          // RMS volume, 0.0-1.0 (smooth)
waveform_peak_scaled    // Peak amplitude, 0.0-1.0 (punchy)
silence                 // bool: is audio silent?
novelty_curve[5]        // Spectral change for beat/color shift detection
```

### Config (read via frame_config)
```cpp
frame_config.PHOTONS       // Brightness 0.0-1.0
frame_config.SATURATION    // Color saturation 0.0-1.0
frame_config.MOOD          // Smoothing amount 0.0-1.0
frame_config.MIRROR_ENABLED // bool
```

---

## Output Buffer

```cpp
leds_16[160]  // CRGB16 format (16-bit fixed-point RGB)
              // Write here to display pixels

// Structure:
struct CRGB16 {
    SQ15x16 r;  // 0.0 - 1.0
    SQ15x16 g;  // 0.0 - 1.0
    SQ15x16 b;  // 0.0 - 1.0
};
```

---

## Common Operations

### Create Color
```cpp
// HSV (easiest)
leds_16[i] = hsv(hue, saturation, brightness);  // All 0.0-1.0

// Direct RGB
leds_16[i].r = 1.0;
leds_16[i].g = 0.5;
leds_16[i].b = 0.0;
```

### Mirror Display (symmetric)
```cpp
mirror_image_downwards(leds_16);  // Copy right to left, reversed
```

### Fade/Decay (trails)
```cpp
for (int i = 0; i < NATIVE_RESOLUTION; i++) {
    leds_16[i].r *= 0.95;  // 5% fade
    leds_16[i].g *= 0.95;
    leds_16[i].b *= 0.95;
}
```

### Smooth a Value (anti-flicker)
```cpp
static SQ15x16 smooth = 0;
smooth = value * 0.3 + smooth * 0.7;  // 30% new, 70% old
```

---

## The 8 Visualization Modes

| ID | Name | Input | Effect |
|----|------|-------|--------|
| 0 | GDFT | spectrogram | Frequency bars, rainbow colors |
| 1 | Chromagram | chromagram | 12-note gradient |
| 2 | Chromagram Dots | chromagram | 12 bouncing dots |
| 3 | Bloom | chromagram + peak | Waves from center |
| 4 | VU Dot | audio_vu_level | Single bouncing dot |
| 5 | Kaleidoscope | freq bands | Perlin noise patterns |
| 6 | Quantum Collapse | chromagram | Particle physics |
| 7 | Waveform | waveform[] | Oscilloscope display |

---

## Mode Implementation Template

```cpp
void light_mode_example() {
    // 1. Clear or seed buffer
    memset(leds_16, 0, sizeof(CRGB16) * NATIVE_RESOLUTION);

    // 2. Read audio data
    SQ15x16 bass = spectrogram_smooth[0];
    SQ15x16 energy = audio_vu_level;

    // 3. Render visualization
    for (uint16_t i = 0; i < NATIVE_RESOLUTION; i++) {
        SQ15x16 hue = (SQ15x16)i / NATIVE_RESOLUTION;
        SQ15x16 brightness = spectrogram_smooth[i % 96];
        leds_16[i] = hsv(hue, frame_config.SATURATION, brightness);
    }

    // 4. Mirror if symmetric
    mirror_image_downwards(leds_16);
}
```

---

## Adding a New Mode

1. **Add enum** in `main.cpp:6-18`:
   ```cpp
   LIGHT_MODE_YOURMODE,  // Before NUM_MODES
   ```

2. **Implement function** in `lightshow_modes.h`

3. **Add to switch** in `main.cpp:448-469`:
   ```cpp
   } else if (frame_config.LIGHTSHOW_MODE == LIGHT_MODE_YOURMODE) {
       light_mode_yourmode();
   }
   ```

---

## Common Bugs

| Symptom | Cause | Fix |
|---------|-------|-----|
| Black display | Brightness = 0 | Check brightness calc |
| Flickering | Using `spectrogram` | Use `spectrogram_smooth` |
| Half dark | No mirror | Add `mirror_image_downwards()` |
| White overload | Values > 1.0 | Clamp to 0.0-1.0 |
| Stuttering | Debug prints | Remove/reduce prints |

---

## Performance Rules

- Mode must complete in **< 1ms**
- Use `spectrogram_smooth`, not raw `spectrogram`
- No `delay()` calls in render loop
- Use fixed-point (`SQ15x16`) for math
- Read config via `frame_config`, not `CONFIG`

---

## Quick Reference

```
NATIVE_RESOLUTION = 160 (LED count)
NUM_FREQS = 96 (frequency bins)
Frame rate target = 120+ FPS
System latency = 15-22ms

Frequency mapping:
  Bin 0   = 55 Hz (A1, low bass)
  Bin 12  = 110 Hz (A2)
  Bin 24  = 220 Hz (A3)
  Bin 36  = 440 Hz (A4, middle A)
  Bin 48  = 880 Hz (A5)
  Bin 60  = 1760 Hz (A6)
  Bin 72  = 3520 Hz (A7)
  Bin 84  = 7040 Hz (A8)
  Bin 95  = 13289 Hz (high treble)

Chromagram mapping:
  [0]=C [1]=C# [2]=D [3]=D# [4]=E [5]=F
  [6]=F# [7]=G [8]=G# [9]=A [10]=A# [11]=B
```

---

## Documentation Files

- `docs/TECHNICAL_AUDIT_REPORT.md` — Full system analysis
- `docs/VISUALIZATION_DEV_GUIDE.md` — Detailed dev guide
- `docs/AGENT_CONTEXT_BRIEF.md` — This file (quick reference)

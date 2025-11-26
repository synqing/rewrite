# Visualization Mode Developer Guide

## Quick Reference for Modifying Visual Effects

This guide helps developers understand, debug, and modify the K1 Lightwave visualization modes. It focuses on **practical knowledge** needed to make changes.

---

## 1. Essential Mental Model

### 1.1 The Core Loop

Every frame, the system does this:

```
[Audio In] → [Frequency Analysis] → [Smoothed Data] → [Mode Renderer] → [Effects] → [LEDs Out]
```

**Your visualization mode receives:**
- `spectrogram_smooth[96]` — Frequency magnitudes (0.0–1.0 each bin)
- `chromagram_smooth[12]` — Musical notes C through B (0.0–1.0 each)
- `audio_vu_level` — Overall volume (0.0–1.0)
- `waveform_peak_scaled` — Current audio peak (0.0–1.0)

**Your mode writes to:**
- `leds_16[160]` — The LED buffer (CRGB16 format, 0.0–1.0 per channel)

### 1.2 Data Flow Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                    WHAT YOUR MODE SEES                          │
└─────────────────────────────────────────────────────────────────┘

FREQUENCY DATA (96 bins, musical notes A1 to ~E10):
spectrogram_smooth[0]  = 55 Hz (A1, bass)
spectrogram_smooth[12] = 110 Hz (A2)
spectrogram_smooth[24] = 220 Hz (A3)
spectrogram_smooth[36] = 440 Hz (A4, middle A)
spectrogram_smooth[48] = 880 Hz (A5)
spectrogram_smooth[60] = 1760 Hz (A6)
spectrogram_smooth[72] = 3520 Hz (A7)
spectrogram_smooth[84] = 7040 Hz (A8, treble)
spectrogram_smooth[95] = 13289 Hz (~E10)

CHROMAGRAM (12 notes, summed across octaves):
chromagram_smooth[0]  = C  (all C notes combined)
chromagram_smooth[1]  = C#
chromagram_smooth[2]  = D
chromagram_smooth[3]  = D#
chromagram_smooth[4]  = E
chromagram_smooth[5]  = F
chromagram_smooth[6]  = F#
chromagram_smooth[7]  = G
chromagram_smooth[8]  = G#
chromagram_smooth[9]  = A
chromagram_smooth[10] = A#
chromagram_smooth[11] = B

VOLUME/ENERGY:
audio_vu_level      = RMS energy (smooth, good for size/brightness)
waveform_peak_scaled = Peak amplitude (punchy, good for triggers)
```

### 1.3 LED Buffer Layout

```
LED Index:    0 ──────────── 79 ─── 80 ──────────── 159
              │              │       │               │
              └──── LEFT ────┘       └──── RIGHT ────┘
                           CENTER

Most modes render RIGHT half (80-159) then mirror to LEFT.
This creates symmetric visualizations.
```

---

## 2. Key Files to Know

| File | What It Contains | When to Edit |
|------|------------------|--------------|
| `lightshow_modes.h` | All 8 mode implementations | Adding/modifying modes |
| `led_utilities.h` | Color functions, effects, helpers | Changing colors, adding effects |
| `globals.h` | Shared buffers and state | Adding new state variables |
| `constants.h` | LED count, pin definitions | Hardware changes |

### 2.1 File Locations

```
src/
├── lightshow_modes.h    ← YOUR MAIN WORKSPACE (1,506 lines)
├── led_utilities.h      ← Color/effect helpers (1,867 lines)
├── globals.h            ← State variables (485 lines)
└── constants.h          ← Hardware config (294 lines)
```

---

## 3. Common Patterns

### 3.1 Basic Mode Structure

Every mode follows this pattern:

```cpp
void light_mode_yourmode() {
    // 1. Clear or seed the buffer
    memset(leds_16, 0, sizeof(CRGB16) * NATIVE_RESOLUTION);
    // OR copy previous frame for trails:
    // memcpy(leds_16, leds_16_prev, sizeof(CRGB16) * NATIVE_RESOLUTION);

    // 2. Read audio data
    SQ15x16 energy = audio_vu_level;
    SQ15x16 bass = spectrogram_smooth[0] + spectrogram_smooth[1];
    SQ15x16 treble = spectrogram_smooth[90] + spectrogram_smooth[91];

    // 3. Calculate visuals
    for (uint16_t i = 0; i < NATIVE_RESOLUTION; i++) {
        SQ15x16 brightness = /* your algorithm */;
        SQ15x16 hue = /* your algorithm */;

        leds_16[i] = hsv(hue, frame_config.SATURATION, brightness);
    }

    // 4. Optional: Mirror for symmetry
    mirror_image_downwards(leds_16);
}
```

### 3.2 Color Creation

**HSV (easiest):**
```cpp
// hsv(hue, saturation, value) — all 0.0 to 1.0
leds_16[i] = hsv(0.0, 1.0, 1.0);   // Red
leds_16[i] = hsv(0.33, 1.0, 1.0);  // Green
leds_16[i] = hsv(0.66, 1.0, 1.0);  // Blue
leds_16[i] = hsv(hue_position, frame_config.SATURATION, brightness);
```

**Direct RGB:**
```cpp
leds_16[i].r = 1.0;  // Full red
leds_16[i].g = 0.5;  // Half green
leds_16[i].b = 0.0;  // No blue
```

**From chromagram (musical colors):**
```cpp
// note_colors[12] maps notes to hues
SQ15x16 hue = note_colors[note_index];  // 0-11 = C through B
leds_16[i] = hsv(hue + hue_position, frame_config.SATURATION, brightness);
```

### 3.3 Common Operations

**Mirror (symmetric display):**
```cpp
mirror_image_downwards(leds_16);  // Copies right half to left, reversed
```

**Fade/decay (trails):**
```cpp
for (int i = 0; i < NATIVE_RESOLUTION; i++) {
    leds_16[i].r *= 0.95;  // 5% fade per frame
    leds_16[i].g *= 0.95;
    leds_16[i].b *= 0.95;
}
```

**Blend two colors:**
```cpp
CRGB16 result;
SQ15x16 mix = 0.5;  // 50% blend
result.r = color1.r * (1.0 - mix) + color2.r * mix;
result.g = color1.g * (1.0 - mix) + color2.g * mix;
result.b = color1.b * (1.0 - mix) + color2.b * mix;
```

**Shift/scroll LEDs:**
```cpp
// Shift right (bloom outward effect)
for (int i = NATIVE_RESOLUTION - 1; i > 0; i--) {
    leds_16[i] = leds_16[i - 1];
}

// Shift left
for (int i = 0; i < NATIVE_RESOLUTION - 1; i++) {
    leds_16[i] = leds_16[i + 1];
}
```

### 3.4 Smoothing/Interpolation

**Exponential smoothing (anti-flicker):**
```cpp
static SQ15x16 smoothed_value = 0;
SQ15x16 alpha = 0.3;  // Lower = smoother, slower response
smoothed_value = current_value * alpha + smoothed_value * (1.0 - alpha);
```

**Asymmetric attack/release:**
```cpp
if (current > smoothed) {
    smoothed += (current - smoothed) * 0.5;   // Fast attack (50%)
} else {
    smoothed -= (smoothed - current) * 0.1;   // Slow release (10%)
}
```

---

## 4. Existing Modes Explained

### 4.1 GDFT Spectrum (Mode 0)

**Purpose:** Show all 96 frequency bins as color bars

**Algorithm:**
1. Map LED position (0-79) to frequency bin (0-95)
2. Interpolate between adjacent bins for smooth display
3. Apply contrast curve for punchier response
4. Color by frequency (bass=red, treble=blue)
5. Mirror to other half

**Key variables:**
- `spectrogram_smooth[96]` — Input data
- `interpolate_hue()` — Maps bin to color

**Location:** `lightshow_modes.h:95-159`

---

### 4.2 Bloom (Mode 3)

**Purpose:** Waves emanate from center, color determined by music

**Algorithm:**
1. Copy previous frame (for persistence)
2. Shift all LEDs outward from center
3. Fade shifted LEDs (decay)
4. Inject new color at center based on chromagram
5. New color brightness = current audio peak

**Key variables:**
- `leds_16_prev[]` — Previous frame (passed as parameter)
- `waveform_peak_scaled` — Controls injection brightness
- `chromagram_smooth[]` — Determines injection color

**Location:** `lightshow_modes.h:300-446`

**Common issues:**
- "Waves too fast" → Reduce shift speed or increase decay
- "Colors wrong" → Check chromagram reading logic
- "Center dark" → Check waveform_peak_scaled threshold

---

### 4.3 Waveform (Mode 7)

**Purpose:** Oscilloscope-style display of audio waveform

**Algorithm:**
1. Seed buffer with previous frame (trails)
2. Fade previous frame
3. Map waveform samples to LED positions
4. Color based on amplitude or frequency content
5. Draw new waveform on top

**Key variables:**
- `waveform[1024]` — Raw audio samples
- `waveform_fixed_point[1024]` — Normalized version
- `leds_16_prev[]` — For trail effect
- `waveform_last_color_primary` — Persistent color state

**Location:** `lightshow_modes.h:1400-1506`

**Common issues:**
- "Display invisible" → Color may be black, check color assignment
- "Too jittery" → Add smoothing or increase trail persistence
- "Wrong scale" → Check waveform value range mapping

---

### 4.4 VU Dot (Mode 4)

**Purpose:** Single dot that bounces with volume

**Algorithm:**
1. Clear buffer
2. Calculate dot position from audio_vu_level
3. Apply smoothing for natural movement
4. Draw dot at calculated position
5. Optional: Add trail/blur around dot

**Key variables:**
- `audio_vu_level` — Primary input
- Static position smoothers

**Location:** `lightshow_modes.h:525-568`

---

### 4.5 Kaleidoscope (Mode 5)

**Purpose:** Organic color patterns driven by frequency bands

**Algorithm:**
1. Calculate bass/mid/treble energy
2. Use Perlin noise with audio-driven parameters
3. Three independent noise channels for R, G, B
4. Frequency content modulates noise speed/scale

**Key variables:**
- `inoise16()` — FastLED Perlin noise function
- Bass/mid/high frequency sums

**Location:** `lightshow_modes.h:570-697`

---

### 4.6 Quantum Collapse (Mode 6)

**Purpose:** Complex particle system with physics

**Algorithm:**
1. 12 particles (one per musical note)
2. Particle spawn triggered by note onset
3. Physics: velocity, acceleration, friction
4. Particles interact with probability field
5. Beat detection triggers "collapse" events

**Key variables:**
- Particle arrays (position, velocity, color)
- Beat detection state
- Probability field

**Location:** `lightshow_modes.h:699-1398` (700 lines!)

**Note:** This is the most complex mode. Study it carefully before modifying.

---

## 5. Adding a New Mode

### Step 1: Define the enum

In `main.cpp` (line ~6-18):
```cpp
enum lightshow_modes {
    LIGHT_MODE_GDFT,
    LIGHT_MODE_GDFT_CHROMAGRAM,
    // ... existing modes ...
    LIGHT_MODE_WAVEFORM,
    LIGHT_MODE_YOURMODE,        // ← Add here
    NUM_MODES
};
```

### Step 2: Implement the function

In `lightshow_modes.h`:
```cpp
void light_mode_yourmode() {
    // Clear buffer
    memset(leds_16, 0, sizeof(CRGB16) * NATIVE_RESOLUTION);

    // Your visualization logic here
    for (uint16_t i = 0; i < NATIVE_RESOLUTION; i++) {
        SQ15x16 brightness = spectrogram_smooth[i % NUM_FREQS];
        SQ15x16 hue = (SQ15x16)i / NATIVE_RESOLUTION;
        leds_16[i] = hsv(hue + hue_position, frame_config.SATURATION, brightness);
    }
}
```

### Step 3: Add to the render switch

In `main.cpp` (`led_thread` function, ~line 448-469):
```cpp
} else if (frame_config.LIGHTSHOW_MODE == LIGHT_MODE_YOURMODE) {
    light_mode_yourmode();
}
```

### Step 4: Add name string (optional)

In `system.h` (`generate_mode_names` function):
```cpp
case LIGHT_MODE_YOURMODE:
    strcpy(&mode_names[mode * 32], "Your Mode Name");
    break;
```

---

## 6. Debugging Tips

### 6.1 Serial Debug Output

Add temporary debug prints:
```cpp
// In your mode function
static uint32_t last_debug = 0;
if (millis() - last_debug > 1000) {  // Once per second
    USBSerial.printf("DEBUG: vu=%.3f, peak=%.3f, chroma[0]=%.3f\n",
        float(audio_vu_level),
        float(waveform_peak_scaled),
        float(chromagram_smooth[0]));
    last_debug = millis();
}
```

### 6.2 Visual Debug

Make one LED show a specific value:
```cpp
// LED 0 shows audio level as brightness
leds_16[0] = hsv(0.0, 1.0, audio_vu_level);  // Red = audio level

// LED 1 shows bass
leds_16[1] = hsv(0.3, 1.0, spectrogram_smooth[0]);  // Green = bass
```

### 6.3 Common Problems

| Symptom | Likely Cause | Fix |
|---------|--------------|-----|
| LEDs all black | Color calculation returning 0 | Check brightness calculation |
| LEDs all white | Values > 1.0 not clamped | Ensure 0.0-1.0 range |
| Flickering | No smoothing on input data | Use `spectrogram_smooth` not `spectrogram` |
| One frame flash then black | Buffer overwritten each frame | Check if clearing when shouldn't |
| Colors wrong | Hue out of 0-1 range | Wrap hue: `while (h > 1) h -= 1;` |
| Half display dark | Not mirroring | Add `mirror_image_downwards(leds_16);` |
| Stuttering | Debug prints too frequent | Reduce print frequency |

### 6.4 Performance Check

If your mode runs slow:
```cpp
uint32_t start = micros();
// ... your code ...
uint32_t elapsed = micros() - start;
if (elapsed > 1000) {  // More than 1ms
    USBSerial.printf("Mode took %lu us\n", elapsed);
}
```

Target: < 1ms for mode rendering

---

## 7. Important Variables Reference

### 7.1 Audio Data (Read-Only)

| Variable | Type | Range | Description |
|----------|------|-------|-------------|
| `spectrogram[96]` | SQ15x16[] | 0.0-1.0 | Raw frequency data (flickery) |
| `spectrogram_smooth[96]` | SQ15x16[] | 0.0-1.0 | Smoothed frequency data (use this!) |
| `chromagram_smooth[12]` | SQ15x16[] | 0.0-1.0 | Musical notes C-B |
| `audio_vu_level` | SQ15x16 | 0.0-1.0 | RMS volume |
| `waveform_peak_scaled` | float | 0.0-1.0 | Peak amplitude |
| `waveform[1024]` | short[] | -32767 to 32767 | Raw audio samples |
| `silence` | bool | true/false | Is audio silent? |

### 7.2 Configuration (Read via frame_config)

| Variable | Type | Range | Description |
|----------|------|-------|-------------|
| `frame_config.LIGHTSHOW_MODE` | uint8_t | 0-7 | Current mode |
| `frame_config.PHOTONS` | float | 0.0-1.0 | Brightness |
| `frame_config.SATURATION` | float | 0.0-1.0 | Color saturation |
| `frame_config.MOOD` | float | 0.0-1.0 | Smoothing amount |
| `frame_config.MIRROR_ENABLED` | bool | - | Mirror display |

### 7.3 Color State

| Variable | Type | Description |
|----------|------|-------------|
| `hue_position` | SQ15x16 | Auto-shifting base hue (0.0-1.0) |
| `chromatic_mode` | bool | Use chromagram for colors |
| `note_colors[12]` | float[] | Hue values for each note |

### 7.4 LED Buffers (Write)

| Buffer | Use Case |
|--------|----------|
| `leds_16[160]` | Primary output buffer |
| `leds_16_prev[160]` | Previous frame (for trails/bloom) |
| `leds_16_fx[160]` | Temporary effects buffer |
| `leds_16_temp[160]` | Scratch space |

### 7.5 Constants

| Constant | Value | Description |
|----------|-------|-------------|
| `NATIVE_RESOLUTION` | 160 | Number of LEDs |
| `NUM_FREQS` | 96 | Frequency bins |
| `SAMPLE_HISTORY_LENGTH` | 4096 | Audio buffer size |

---

## 8. Code Snippets Library

### 8.1 Map Frequency to Color (Rainbow)

```cpp
SQ15x16 get_frequency_color(uint8_t bin) {
    // bin 0 (bass) = red, bin 95 (treble) = violet
    return (SQ15x16)bin / NUM_FREQS;
}
```

### 8.2 Get Dominant Note

```cpp
uint8_t get_dominant_note() {
    uint8_t max_note = 0;
    SQ15x16 max_val = 0;
    for (uint8_t i = 0; i < 12; i++) {
        if (chromagram_smooth[i] > max_val) {
            max_val = chromagram_smooth[i];
            max_note = i;
        }
    }
    return max_note;
}
```

### 8.3 Beat Detection (Simple)

```cpp
bool is_beat() {
    static SQ15x16 avg = 0;
    static SQ15x16 threshold = 0.3;

    avg = avg * 0.95 + audio_vu_level * 0.05;

    if (audio_vu_level > avg + threshold) {
        return true;
    }
    return false;
}
```

### 8.4 Smooth Position Tracking

```cpp
SQ15x16 smooth_position(SQ15x16 target) {
    static SQ15x16 current = 0;
    SQ15x16 speed = 0.1;  // Adjust for responsiveness

    current += (target - current) * speed;
    return current;
}
```

### 8.5 Draw Dot with Blur

```cpp
void draw_dot(uint16_t center, CRGB16 color, SQ15x16 radius) {
    for (int16_t i = center - 3; i <= center + 3; i++) {
        if (i >= 0 && i < NATIVE_RESOLUTION) {
            SQ15x16 dist = abs(i - center);
            SQ15x16 intensity = max(0.0, 1.0 - dist / radius);
            leds_16[i].r += color.r * intensity;
            leds_16[i].g += color.g * intensity;
            leds_16[i].b += color.b * intensity;
        }
    }
}
```

### 8.6 Frequency Band Energy

```cpp
SQ15x16 get_bass()   {
    SQ15x16 sum = 0;
    for (int i = 0; i < 20; i++) sum += spectrogram_smooth[i];
    return sum / 20;
}

SQ15x16 get_mids()   {
    SQ15x16 sum = 0;
    for (int i = 20; i < 60; i++) sum += spectrogram_smooth[i];
    return sum / 40;
}

SQ15x16 get_treble() {
    SQ15x16 sum = 0;
    for (int i = 60; i < 96; i++) sum += spectrogram_smooth[i];
    return sum / 36;
}
```

---

## 9. Gotchas & Warnings

### ⚠️ Don't Do This

```cpp
// BAD: Using raw spectrogram (flickery!)
SQ15x16 val = spectrogram[i];

// GOOD: Use smoothed version
SQ15x16 val = spectrogram_smooth[i];
```

```cpp
// BAD: Blocking delay in render loop
delay(10);  // WILL CAUSE STUTTERING

// GOOD: Use frame-based timing
static uint32_t last_action = 0;
if (millis() - last_action > 100) {
    // do thing
    last_action = millis();
}
```

```cpp
// BAD: Modifying CONFIG directly in mode
CONFIG.PHOTONS = 0.5;  // Side effects!

// GOOD: Use frame_config (read-only snapshot)
SQ15x16 brightness = frame_config.PHOTONS;
```

```cpp
// BAD: Forgetting to clamp values
leds_16[i].r = some_calculation;  // Might be > 1.0 or < 0.0

// GOOD: Clamp or use hsv() which handles it
leds_16[i].r = max(0.0, min(1.0, some_calculation));
```

### ⚠️ Thread Safety

- Mode code runs on **Core 1**
- Audio data updated on **Core 0**
- **Safe:** Reading `spectrogram_smooth`, `chromagram_smooth`, `audio_vu_level`
- **Unsafe:** Writing to any shared audio variables

### ⚠️ Performance Budget

Your mode should complete in **< 1ms**.

If you need heavy computation:
- Pre-compute lookup tables
- Use fixed-point math (SQ15x16)
- Avoid division (multiply by reciprocal instead)
- No floating point `sin()`/`cos()` in loops

---

## 10. Testing Checklist

Before committing changes:

- [ ] Mode compiles without warnings
- [ ] Mode renders correctly in isolation
- [ ] Works with `MIRROR_ENABLED` true and false
- [ ] Responds to silence appropriately
- [ ] No visible flickering
- [ ] Colors respect `SATURATION` setting
- [ ] Brightness respects `PHOTONS` setting
- [ ] Frame rate stays above 100 FPS
- [ ] No serial debug spam left in code
- [ ] Works on secondary LED strip if applicable

---

## Quick Links

- **Mode implementations:** `src/lightshow_modes.h`
- **Color helpers:** `src/led_utilities.h:75-400`
- **Effect functions:** `src/led_utilities.h:1200-1400`
- **Configuration:** `src/globals.h:48-128`
- **Audio data:** `src/globals.h:176-220`
- **LED buffers:** `src/globals.h:250-270`

---

*Last updated: November 2025*

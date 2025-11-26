# K1 Lightwave Specification Lock

**Purpose:** Single source of truth for all canonical specifications. This document prevents drift between documentation and code.

**Last Updated:** November 27, 2025
**Version:** 1.0 (LOCKED)

---

## 1. System Architecture

### 1.1 Hardware Platform
- **Microcontroller:** ESP32-S3 (Xtensa LX7 dual-core @ 240MHz)
- **SRAM:** 512KB + 8MB PSRAM available
- **Flash:** 16MB with OTA partitioning
- **Audio Input:** SPH0645 I2S MEMS microphone
- **LED Output:** WS2812B addressable LEDs via FastLED

### 1.2 Dual-Core Execution Model
- **Core 0 (Höher Priority):** Audio processing + system management
  - Task: `main_loop_thread()` (Priority 2, 16KB stack)
  - Runs: I2S capture, GDFT, VU calculation, novelty detection, color shift, config persistence, watchdog reset
- **Core 1 (Lower Priority):** LED rendering
  - Task: `led_thread()` (Priority 1, 8KB stack)
  - Runs: Frame config caching, smoothing, mode rendering, effects chain, FastLED output, FPS calculation

### 1.3 Synchronization
- **Mechanism:** Single-core atomicity via FreeRTOS scheduler (no mutexes)
- **Data Flow:** Unidirectional (Audio writes on Core 0 → Visualization reads on Core 1)
- **Scheduler Guarantee:** Only one task runs at a time; prevents race conditions

---

## 2. Audio Processing Pipeline

### 2.1 Input Configuration
- **Sample Rate:** 16,000 Hz (16kHz)
- **Bit Depth:** 32-bit
- **Channel Format:** Left channel only (I2S_CHANNEL_FMT_ONLY_LEFT)
- **DMA Buffers:** 8 × 512 bytes (4KB total, ~4ms margin)
- **Timeout:** 10ms acceptable wait for I2S read

### 2.2 Audio Analysis (GDFT)
- **Algorithm:** Goertzel-based Discrete Fourier Transform
- **Frequency Bins:** 96 (musical note spacing, not linear FFT)
- **Frequency Range:** 55 Hz (A1, bass) to ~13,289 Hz (high treble)
- **Block Size:** Variable per bin (calculated for musical spacing)
- **Fixed-Point Format:** Q14 coefficients, SQ15x16 for output
- **Performance Target:** GDFT computation 2-5ms per frame (< 5ms acceptable)
- **Noise Floor Calibration:** 256-frame learning period
- **AGC (Automatic Gain Control):** Asymmetric attack/release normalization

### 2.3 Audio Outputs
- **`spectrogram[96]`** - Raw frequency bins (0.0-1.0, unstable)
- **`spectrogram_smooth[96]`** - EMA-smoothed frequency bins (0.0-1.0, for visualization)
- **`chromagram_smooth[12]`** - Musical note energy (C through B, 0.0-1.0 each)
- **`audio_vu_level`** - RMS volume meter (0.0-1.0, smooth)
- **`waveform_peak_scaled`** - Peak amplitude (0.0-1.0, punchy)
- **`novelty_curve[5]`** - Spectral flux history for beat/color shift detection
- **`waveform[1024]`** - Time-domain audio samples for waveform mode
- **`silence`** - Boolean silence detection flag

### 2.4 Audio State Classes
- **`AudioRawState`** - Encapsulates: I2S samples, waveform history, DC offset
- **`AudioProcessedState`** - Encapsulates: processed waveforms, volume metrics, silence flags
- **Memory Guards:** `GUARD_MAGIC` protection for corruption detection

---

## 3. LED Output Pipeline

### 3.1 Display Configuration
- **Primary Strip Resolution:** 160 WS2812B LEDs (NATIVE_RESOLUTION = 160)
- **Secondary Strip:** Independent rendering possible (GPIO 5)
- **Color Format:** CRGB16 (16-bit fixed-point RGB)
  - Range: 0.0 to 1.0 per channel
  - Precision: 1/65536 ≈ ±0.0015%

### 3.2 Visualization Modes
All 8 modes documented and locked:
1. **GDFT** - Frequency bars with rainbow spectrum (linear mapping)
2. **Chromagram** - 12-note gradient visualization
3. **Chromagram Dots** - 12 discrete note indicators
4. **Bloom** - Waves radiating from center with spectral color
5. **VU Dot** - Single bouncing dot tracking volume
6. **Kaleidoscope** - 3-channel Perlin noise driven by frequency bands
7. **Quantum Collapse** - Particle physics simulation
8. **Waveform** - Time-domain oscilloscope with trails

### 3.3 Effects Chain
Applied in sequence:
1. **Prism Effect** - Spectral color variation
2. **Incandescent Filter** - Warm color temperature
3. **Bulb Cover** - Brightness attenuation
4. **Temporal Dithering** - 8-frame Bayer matrix pattern

### 3.4 Color Management
- **Color Space:** HSV (Hue, Saturation, Value)
- **Auto-Shift:** Hue position tracking driven by novelty_curve
- **Smoothing:** EMA-based color blending
- **Configuration:**
  - `PHOTONS` (0.0-1.0) - Master brightness
  - `SATURATION` (0.0-1.0) - Color saturation
  - `MOOD` (0.0-1.0) - Smoothing amount
  - `MIRROR_ENABLED` - Symmetric display toggle

### 3.5 Rendering Performance
- **Mode Render Time:** < 0.5-1.0ms per frame
- **Effects Chain:** < 0.3-0.5ms
- **Total Frame Time:** < 1ms (strict budget)
- **Target FPS:** 120+ (measured: 86-120+)

---

## 4. System Timing and Performance

### 4.1 Frame Timing
- **Target FPS:** 120
- **Frame Period:** ~8.3ms (1000/120)
- **Actual Measured:** 86-120+ FPS
- **Total Latency Target:** ≤ 22ms (audio → LED feedback)

### 4.2 Latency Breakdown (Per-Frame Average)
| Component | Time | % of 16ms |
|-----------|------|----------|
| I2S Read | 10ms | 62% (timeout) |
| GDFT | 2-5ms | 12-31% |
| VU/Novelty | 0.2ms | 1% |
| Mode Render | 0.5-1.0ms | 3-6% |
| Effects | 0.3-0.5ms | 2-3% |
| FastLED Output | 1-2ms | 6-12% |
| **Total** | **13-18ms** | **81-112%** |

**Note:** I2S read is blocking but acceptable (timeout-based, not CPU-blocking). Total latency 15-22ms is excellent for real-time visualization.

### 4.3 Performance Targets (Locked)
- **GDFT latency:** < 5ms
- **LED FPS:** ≥ 120
- **Total system latency:** ≤ 22ms
- **Mode render time:** < 1ms
- **CPU usage:** ≤ 30%
- **Free heap:** ≥ 100KB
- **Power consumption:** ≤ 1500mA (current limiting enforced)

### 4.4 Performance Regression Thresholds
- **GDFT time:** ±10% acceptable
- **Frequency resolution:** ±5% acceptable
- **LED FPS:** ±2% acceptable (must stay ≥120)
- **Total latency:** ±5% acceptable
- **Memory:** ±10% acceptable

---

## 5. Key Constants (Locked)

### 5.1 Audio Constants
```cpp
DEFAULT_SAMPLE_RATE = 16000
SAMPLE_HISTORY_LENGTH = 4096  // ~256ms buffer
SAMPLES_PER_CHUNK = 256       // 8ms window
NUM_FREQS = 96                // Frequency bins
SPECTRAL_HISTORY_LENGTH = 5   // Frame history for novelty
```

### 5.2 LED Constants
```cpp
NATIVE_RESOLUTION = 160       // LED count
NUM_MODES = 8                 // Visualization modes
MAX_BRIGHTNESS = 1.0          // CRGB16 output range
COLOR_ORDER = GRB             // WS2812B byte order
```

### 5.3 GPIO Pin Assignments (Locked)
```cpp
// Audio (I2S)
I2S_BCLK_PIN = 14
I2S_LRCLK_PIN = 12
I2S_DIN_PIN = 13
I2S_NUM = I2S_NUM_0

// LED
LED_PRIMARY_PIN = 4
LED_SECONDARY_PIN = 5
```

### 5.4 Task Configuration (Locked)
```cpp
AUDIO_TASK_PRIORITY = 2       // Higher priority
LED_TASK_PRIORITY = 1         // Lower priority
AUDIO_STACK_SIZE = 16384      // Bytes
LED_STACK_SIZE = 8192         // Bytes
TARGET_FPS = 120
```

### 5.5 Power Configuration (Locked)
```cpp
MAX_CURRENT_MA = 1500         // Current limit
LED_MAX_POWER_V = 5           // Voltage
```

---

## 6. Specialist Domains (Locked)

### 6.1 Audio DSP Specialist
**Owns:**
- I2S microphone interface, DMA management
- GDFT algorithm and optimization
- Frequency bin calculation, A-weighting
- Noise floor calibration, AGC normalization
- VU meter, novelty/beat detection
- Audio state encapsulation

**Outputs Controlled:**
- `spectrogram[96]`, `spectrogram_smooth[96]`
- `chromagram_smooth[12]`
- `audio_vu_level`, `waveform_peak_scaled`
- `novelty_curve[5]`

**Cannot Modify:**
- LED rendering, FastLED output, threading, hardware pins

**Performance Constraint:**
- GDFT < 5ms

### 6.2 Visualization Specialist
**Owns:**
- All 8 visualization modes
- Primary and secondary LED strip rendering
- Color space conversions (HSV ↔ RGB)
- Effect chain (Prism, Incandescent, Bulb, Dithering)
- Color smoothing, blending, auto-shift
- LED buffer management (primary, secondary, FX)
- Temporal dithering, hue tracking

**Outputs Controlled:**
- `leds_16[160]` (primary strip)
- `leds_16_secondary[160]` (secondary strip)
- `leds_16_prev[160]`, `leds_16_prev_secondary[160]`
- `hue_position`, color shift state

**Cannot Modify:**
- Audio analysis, frequency calculation, threading, hardware I2S/SPI timing

**Performance Constraint:**
- Mode render < 1ms

### 6.3 System Integration Specialist
**Owns:**
- FreeRTOS task creation, scheduling, management
- Core pinning (Core 0 audio, Core 1 LED)
- Frame timing, FPS tracking
- Performance monitoring, latency measurement
- Shared data synchronization
- Watchdog timer management
- Memory allocation and budgeting
- User input handling (knobs, buttons)
- Configuration persistence (LittleFS)

**Outputs Controlled:**
- Task creation and scheduling
- Performance metrics, FPS data
- Memory tracking
- Configuration state snapshots
- User input events

**Cannot Modify:**
- Audio algorithms, visualization modes, hardware pins, dependencies

**Performance Constraints:**
- FPS ≥ 120, latency ≤ 22ms, memory < 50KB, no watchdog timeouts

### 6.4 Hardware/Platform Specialist
**Owns:**
- ESP32-S3 platform features
- I2S microphone interface
- FastLED/WS2812B LED output
- GPIO pin configuration
- DMA setup and management
- Power management, current limiting
- Serial/USB communication
- OTA firmware updates

**Outputs Controlled:**
- I2S buffer capture
- LED output timing
- GPIO configuration
- Current limiting

**Cannot Modify:**
- Audio algorithms, visualization, threading model

**Performance Constraints:**
- I2S capture reliable, LED timing correct, power ≤ 1500mA

### 6.5 Architecture Specialist
**Owns:**
- Overall system design review
- Design pattern identification
- Refactoring coordination
- Technical debt assessment
- Module boundaries and coupling
- Code review for architectural impact
- Documentation of design decisions

**Cannot Modify Directly:**
- Specific algorithms, low-level implementations, performance tuning

**Key Responsibility:**
- Prevent circular dependencies, maintain module boundaries, ensure acyclic data flow

---

## 7. Data Flow (Locked)

### 7.1 Complete Signal Flow
```
I2S Microphone (16kHz, 32-bit, SPH0645)
    ↓
Audio Capture (Core 0, DMA ring buffer)
    ├── DC Removal
    ├── Sensitivity Gain
    └── Sliding Window (4096 samples)
        ↓
    GDFT Analysis (96 Goertzel bins)
        ├── Fast Square Root
        ├── Noise Reduction
        ├── EMA Smoothing
        └── AGC Normalization
            ↓
        spectrogram_smooth[96]
        chromagram_smooth[12]
        audio_vu_level
        waveform_peak_scaled
        novelty_curve[5]
            ↓
LED Rendering (Core 1)
    ├── Mode Render (8 modes)
    ├── Effects Chain
    │   ├── Prism Effect
    │   ├── Incandescent Filter
    │   └── Bulb Cover
    ├── Brightness Scaling
    └── Temporal Dithering
        ↓
    leds_16[160]
    leds_16_secondary[160]
        ↓
    FastLED Output
        ↓
    WS2812B LEDs (160 pixels)
```

### 7.2 Integration Points (Locked)

**Audio DSP → Visualization:**
- Sends: spectrogram, chromagram, VU level, novelty
- Receives: None (unidirectional)

**Audio DSP → System:**
- Sends: Latency metrics, timing data
- Receives: Timing constraints

**Visualization → Hardware:**
- Sends: LED data (leds_16[160])
- Receives: None (unidirectional)

**Visualization → System:**
- Sends: Frame completion signal
- Receives: Configuration (frame_config snapshot)

**System → All:**
- Distributes: Timing synchronization, performance metrics
- Manages: Frame timing, input routing, config persistence

**Hardware → All:**
- Provides: Physical constraints, I2S/SPI timing
- Manages: GPIO, power

**Architecture ↔ All:**
- Reviews: Changes affecting boundaries
- Coordinates: Cross-domain refactoring
- Guides: Design decisions

---

## 8. Quality Gates (Locked)

### 8.1 Audio DSP Changes
- [ ] GDFT latency < 5ms
- [ ] No audio dropouts (DMA buffer underruns)
- [ ] Frequency resolution maintained
- [ ] VU meter remains smooth and responsive
- [ ] Novelty detection works correctly
- [ ] Integration doesn't break Visualization latency
- [ ] Backward compatible with spectrogram format

### 8.2 Visualization Changes
- [ ] No visible flicker (use spectrogram_smooth, not spectrogram)
- [ ] Completes in < 1ms
- [ ] FPS remains 120+
- [ ] All 8 modes still work on primary strip
- [ ] Secondary strip renders correctly if enabled
- [ ] Colors respect SATURATION setting
- [ ] Brightness respects PHOTONS setting
- [ ] Works with MIRROR_ENABLED true and false (primary)
- [ ] Color shifts respond appropriately to audio novelty
- [ ] Graceful handling of silence
- [ ] No regression in visual quality

### 8.3 System Integration Changes
- [ ] FPS ≥ 120
- [ ] Latency ≤ 22ms (audio → LED)
- [ ] Memory usage < 50KB (excluding buffers)
- [ ] Watchdog doesn't timeout
- [ ] Both cores fully utilized but not saturated
- [ ] No race conditions
- [ ] Code compiles without warnings
- [ ] User input processed responsively (within 1 frame)
- [ ] Configuration changes applied atomically
- [ ] Configuration persists across power cycles
- [ ] No stalls from input or configuration operations

### 8.4 Hardware Changes
- [ ] I2S audio captured cleanly (no dropouts)
- [ ] LED output timing correct
- [ ] No timing violations
- [ ] Power within 1500mA budget
- [ ] GPIO assignments don't conflict
- [ ] Works on target hardware (ESP32-S3)
- [ ] No unexplained crashes or resets
- [ ] Watchdog doesn't timeout

### 8.5 Architecture Changes
- [ ] Module boundaries clear and respected
- [ ] Data flow remains acyclic
- [ ] New dependencies understood by all specialists
- [ ] No circular imports
- [ ] Impact on all specialists understood
- [ ] No unintended coupling
- [ ] Future extensibility maintained

---

## 9. Integration Testing Protocol (Locked)

All changes must pass before merge:

1. **Audio Isolation Test**
   - Pure GDFT performance (no LED rendering)
   - Measure: latency, accuracy, dropouts

2. **Visual Isolation Test**
   - All 8 modes render correctly
   - No flicker with smooth/raw data
   - Measure: FPS, latency, color accuracy

3. **System Integration Test**
   - Both cores running simultaneously
   - Audio → Visual pipeline
   - Measure: end-to-end latency, FPS, memory

4. **Stress Test**
   - Run for 60 seconds at full load
   - Measure: thermal stability, memory leaks, crashes

5. **Edge Cases Test**
   - Silence detection
   - Loud audio clipping
   - Mode transitions
   - Configuration changes during playback

---

## 10. File Reference Locks (Locked)

### 10.1 Key Source Files
| File | Lines | Purpose |
|------|-------|---------|
| `src/lightshow_modes.h` | 1506 | All 8 visualization mode implementations |
| `src/led_utilities.h` | 1867 | Color functions, effects, helper utilities |
| `src/GDFT.h` | 354 | Goertzel DFT frequency analysis algorithm |
| `src/i2s_audio.h` | 360 | I2S microphone interface and preprocessing |
| `src/main.cpp` | 598 | Task creation, scheduling, main loops |
| `src/globals.h` | 485 | Global state, buffers, shared variables |
| `src/system.h` | 431 | System utilities, FPS tracking |
| `src/constants.h` | 294 | GPIO, audio, LED configuration constants |
| `src/audio_raw_state.h` | 157 | Raw audio data encapsulation |
| `src/audio_processed_state.h` | 238 | Processed audio data encapsulation |
| `src/debug/performance_monitor.h/cpp` | Variable | Performance metrics tracking |

---

## 11. Known Constraints and Limitations (Locked)

### 11.1 Current Constraints
- Single microphone (no stereo)
- Fixed 96 frequency bins (not configurable)
- Local control only (no network sync)
- Linear LED strips only (no 2D matrices)
- Pre-defined modes only (not user-extensible)
- I2S timing fixed at 16kHz

### 11.2 Encoder Status
- **M5Rotate8 Support:** Currently disabled (pending validation)
- **Code Location:** `main.cpp:65`, `main.cpp:187`

---

## 12. Change Control

### 12.1 Permitted Changes
All specialist changes to their own domain are permitted **provided they pass quality gates**.

### 12.2 Restricted Changes
The following require Architecture Specialist approval:
- Changes to data structure formats (spectrogram[96], etc.)
- New cross-domain dependencies
- Module boundary changes
- Algorithm changes affecting multiple domains
- Performance target modifications

### 12.3 Locked Constants
The following constants are **LOCKED** and cannot change without unanimous specialist approval:
- `NATIVE_RESOLUTION = 160` (LED count)
- `NUM_FREQS = 96` (frequency bins)
- `NUM_MODES = 8` (visualization modes)
- `DEFAULT_SAMPLE_RATE = 16000` (16kHz)
- `TARGET_FPS = 120` (FPS target)
- All GPIO pin assignments
- All core priority and stack size assignments

---

## 13. Version Control

| Date | Version | Changes |
|------|---------|---------|
| 2025-11-27 | 1.0 | Initial comprehensive lock; all critical gaps fixed |

---

## 14. How to Use This Document

**This is the canonical reference.** When in doubt:
1. Check this document first
2. Verify specialist system prompts match
3. Verify SPECIALIST_AGENT_TEAM.md matches
4. Verify code matches
5. If discrepancies found, update this document first, then others

**Preventing Drift:**
- All documentation updates must reference this lock
- Performance targets cannot change without updating this document
- Integration points must match these definitions
- Specialist domains must not overlap

---

*K1 Lightwave Specification Lock - Built for accuracy, maintained for consistency.*

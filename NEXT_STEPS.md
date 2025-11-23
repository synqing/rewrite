# K1.Lightwave - Next Steps & Action Items

## Executive Summary
Your build is **production-ready**. This document gives you tactical next steps to enhance code quality, performance, and maintainability.

---

## 🔴 CRITICAL (Do This First - 1-2 Hours)

### 1. Clean Up Disabled Code
**Status**: Quick win
**Time**: 20 minutes

**What to do:**
1. Open `src/main.cpp`
2. **DELETE lines 109-157** (large commented M5Rotate8 initialization block)
3. **DELETE line 65**: `// #include "encoders.h"         // M5Stack Rotate8 encoder handling - DISABLED FOR TIMING TEST`
4. **DELETE line 34**: `// #include "CLEANUP/vendored_libraries/M5ROTATE8/m5rotate8.h"`
5. **DELETE lines 104-107** (encoder globals):
   - `bool g_rotate8_available = false;`
   - `uint32_t g_next_recovery_attempt = 0;`
   - `uint32_t encoder3_button_hold_start = 0;`
   - `bool encoder3_in_contrast_mode = false;`

**Verify**:
```bash
cd K1.Lightwave
pio run -e esp32-s3-sph0645
# Should compile with 0 errors
```

**Result**: main.cpp shrinks from ~500 lines to ~450 lines. Cleaner, clearer code.

---

### 2. Re-enable Audio Guard
**Status**: Safety improvement
**Time**: 5 minutes

**What to do:**
1. Open `src/main.cpp` line 59
2. **CHANGE FROM**:
   ```cpp
   // DISABLED FOR TESTING: Checking if AudioGuard is causing issues
   // #include "audio_guard.h"      // Audio pipeline protection layer
   ```

3. **CHANGE TO**:
   ```cpp
   #include "audio_guard.h"      // Audio pipeline protection layer
   ```

4. Build and test for 30+ minutes:
   ```bash
   pio run -e esp32-s3-sph0645 --target upload --upload-port /dev/cu.usbmodem1101
   # Then monitor device for stability
   ```

**Why**: Audio guard protects against pipeline crashes with extreme inputs

**Result**: Safer audio processing, more stable device

---

### 3. Test & Verify
**Status**: Validation
**Time**: 30 minutes

**Checklist**:
- [ ] Connect device via serial
- [ ] Run `PERF` command - should show normal metrics
- [ ] Play music for 5 minutes - LEDs should respond smoothly
- [ ] Run `PERF STRESS` - 60-second stress test
- [ ] Check serial output for any errors

**Expected Output**:
```
Performance monitoring enabled for 96-bin testing
I2S initialized successfully
LEDs responding to audio
No audio guard errors
```

**If issues**:
- If audio guard causes crashes, we need to debug why (don't just disable)
- Let me know the error messages and I can help fix

---

## 🟡 IMPORTANT (Next Sprint - 4-6 Hours)

### 4. Organize Global Variables
**Status**: Code quality
**Time**: 2 hours
**Difficulty**: Medium

**What to do** (Option A - Recommended):

1. Open `src/globals.h`
2. Add this near the top (after includes):

```cpp
// ===== GROUPED GLOBAL STATE =====

// Benchmark performance tracking
struct BenchmarkState {
    bool running = false;
    uint32_t start_time = 0;
    uint32_t system_fps_sum = 0;
    uint32_t led_fps_sum = 0;
    uint32_t sample_count = 0;
};

// Encoder state (if re-enabling encoders)
struct EncoderState {
    bool available = false;
    uint32_t next_recovery_attempt = 0;
    uint32_t button_hold_start_us = 0;
    bool in_contrast_mode = false;
};

// System state
struct SystemState {
    uint32_t last_frame_us = 0;
    uint32_t frame_count = 0;
};

// ===== GLOBAL INSTANCES =====
BenchmarkState g_benchmark;
EncoderState g_encoder;
SystemState g_system;
```

3. In `src/main.cpp`, replace individual declarations with these struct instances

4. Update references throughout code:
   ```cpp
   // OLD: benchmark_running = true;
   // NEW: g_benchmark.running = true;

   // OLD: last_frame_us = millis();
   // NEW: g_system.last_frame_us = millis();
   ```

5. Compile and test:
   ```bash
   pio run -e esp32-s3-sph0645
   ```

**Why**: Groups related state together, easier to understand dependencies

---

### 5. Create Tuning Configuration
**Status**: Maintainability
**Time**: 1 hour
**Difficulty**: Easy

**What to do:**

1. Create `src/tuning.h`:

```cpp
#ifndef TUNING_H
#define TUNING_H

/// All tunable parameters in one place for easy performance adjustment

namespace Tuning {
    // ===== I2S AUDIO =====
    /// DMA buffer count - increased for better buffering (was 2, now 8)
    constexpr int I2S_DMA_BUFFER_COUNT = 8;

    /// DMA buffer length multiplier
    constexpr int I2S_DMA_BUF_LEN_MULTIPLIER = 2;

    // ===== STATE MACHINE TIMING =====
    /// Minimum time device must stay in a state (prevent jitter)
    constexpr uint32_t MIN_STATE_DURATION_MS = 1500;

    /// Debounce time for state transitions
    constexpr uint32_t STATE_CHANGE_DEBOUNCE_MS = 100;

    // ===== AUDIO DETECTION =====
    /// Silence threshold - below this = silence
    constexpr uint32_t SWEET_SPOT_MIN_LEVEL = 750;

    /// Maximum audio level before clipping
    constexpr uint32_t SWEET_SPOT_MAX_LEVEL = 30000;

    // ===== LED PERFORMANCE =====
    /// Target frame rate (FPS)
    constexpr uint32_t TARGET_FRAME_RATE = 120;

    /// LED update time budget (microseconds)
    /// 120 FPS = 8333us per frame, leave 33us margin
    constexpr uint32_t MAX_LED_UPDATE_TIME_US = 8300;

    // ===== DEBUG =====
    /// Print debug messages every N milliseconds
    constexpr uint32_t DEBUG_PRINT_INTERVAL_MS = 5000;
}

#endif
```

2. In `i2s_audio.h`, replace magic numbers:
   ```cpp
   // OLD: .dma_buf_count = 8,
   // NEW: .dma_buf_count = Tuning::I2S_DMA_BUFFER_COUNT,
   ```

3. Include `tuning.h` in files that need it

**Why**: All knobs in one place, easy to tune performance

---

### 6. Extract Serial Menu to .cpp
**Status**: Code organization
**Time**: 1.5 hours
**Difficulty**: Medium

**Current state**: `serial_menu.h` has 1700+ lines including full implementations

**What to do**:

1. Create `src/serial_menu.cpp`
2. Move all function implementations from `.h` to `.cpp`
3. Keep only declarations in `serial_menu.h`
4. Add to platformio.ini:
   ```ini
   [env:esp32-s3-sph0645]
   # ... existing config ...
   src_filter = +<*> -<.git/> -<.pio>
   ```

5. Compile and test:
   ```bash
   pio run -e esp32-s3-sph0645
   ```

**Why**: Proper C++ organization, reduces binary size, improves compile time

---

## 🟢 NICE-TO-HAVE (Future Phases)

### 7. Add Unit Tests
**Effort**: 8 hours
**Priority**: Medium

Create `tests/test_gdft.cpp`:
```cpp
#include <gtest/gtest.h>
#include "../src/GDFT.h"

TEST(GDFT, FrequencyDetection) {
    // Test that GDFT correctly identifies frequencies
    // Run on desktop (native platform), not device
}
```

### 8. Performance Profiling
**Effort**: 4 hours
**Priority**: Medium

1. Run performance_monitor for 1 hour
2. Identify bottlenecks
3. Optimize top 2-3 hotspots

Expected gains:
- Reduce CPU usage by 5-10%
- Improve frame rate consistency
- Better thermal performance

### 9. Web UI Configuration
**Effort**: 16+ hours
**Priority**: Low

Add real-time LED tuning via web interface instead of serial menu

### 10. OTA Updates
**Effort**: 6 hours
**Priority**: Low

Enable wireless firmware updates

---

## Decision Points

**Need to decide**:

1. **Encoders**: Keep M5Rotate8 support or remove completely?
   - If YES → Refactor properly into dedicated module
   - If NO → Delete all encoder code (already done in step 1)

2. **Audio State Refactor**: Finish Phase 2 or keep as-is?
   - If YES → Complete AudioRawState/ProcessedState migration
   - If NO → Document that Phase 2A/2B is final state

3. **Testing**: Unit tests on desktop?
   - If YES → Set up Google Test framework
   - If NO → Continue with device-only testing

---

## Execution Plan

### Week 1 (Do This Now)
```
Monday:  Steps 1-3 (1.5 hours) - Clean code & safety
Tuesday: Steps 4-6 (4-6 hours) - Refactor globals & tuning
Testing: Full day validation
```

### Week 2+
```
Step 7: Unit tests (as time allows)
Step 8: Performance profiling (if needed)
Step 9-10: Long-term enhancements
```

---

## Testing Each Change

### After Step 1 (Remove Disabled Code)
```bash
pio run -e esp32-s3-sph0645
pio device monitor --port /dev/cu.usbmodem1101 --baud 115200
# Type: V
# Expected: Firmware version shown
```

### After Step 2 (Re-enable Audio Guard)
```bash
pio run -e esp32-s3-sph0645
# Monitor for 30 minutes
# Type: PERF
# Expected: Normal metrics, no audio guard errors
```

### After Step 4 (Global Structs)
```bash
pio run -e esp32-s3-sph0645
# All functionality should work identically
# Type: PERF STRESS
# Expected: 60 second stress test passes
```

### After Step 5 (Tuning.h)
```bash
pio run -e esp32-s3-sph0645
# No functional change, just code organization
```

### After Step 6 (Serial Menu .cpp)
```bash
pio run -e esp32-s3-sph0645
pio device monitor --port /dev/cu.usbmodem1101 --baud 115200
# Type: MODE 1
# Expected: Mode changes work normally
```

---

## Rollback Plan

If any change breaks functionality:

1. **Revert last change**:
   ```bash
   git checkout -- src/main.cpp  # For example
   ```

2. **Rebuild**:
   ```bash
   rm -rf .pio
   pio run -e esp32-s3-sph0645
   ```

3. **Test again**:
   ```bash
   pio device monitor --port /dev/cu.usbmodem1101 --baud 115200
   ```

---

## Success Criteria

### After All Changes ✅
- [ ] Code compiles with 0 errors, 0 warnings
- [ ] Device boots successfully
- [ ] Serial console responsive (`V` command works)
- [ ] LEDs respond to audio (play music, watch effects)
- [ ] Performance stable (`PERF` shows 120+ FPS)
- [ ] Stress test passes (`PERF STRESS` for 60 seconds)
- [ ] No memory leaks or crashes during 1-hour runtime

---

## Questions?

If you get stuck:
1. Check `ARCHITECTURE_IMPROVEMENTS.md` for detailed explanations
2. Reference the code examples in this document
3. Test incremental changes (don't do all at once)
4. Use `git status` to see what changed
5. Always compile and test after each step

---

## Time Investment Summary

| Phase | Time | Impact |
|-------|------|--------|
| **Critical** (Steps 1-3) | 1.5 hrs | High (clean + safe) |
| **Important** (Steps 4-6) | 4-6 hrs | Medium (maintainability) |
| **Nice-to-have** (Steps 7-10) | 34+ hrs | Low-Medium (future) |

**Recommendation**: Do Critical first (this week), Important next sprint, Nice-to-have as time allows.

---

**Ready to start?** Begin with Step 1 (remove disabled code) - it's quick and safe! 🚀

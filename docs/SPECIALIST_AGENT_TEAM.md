# K1 Lightwave Specialist Agent Team Framework

**Purpose:** Prevent regression through deep domain expertise and structured collaboration

**Deployment Model:** "Deploy the best specialists for [task]"

---

## Table of Contents

1. [Team Composition](#1-team-composition)
2. [Specialist Expertise Requirements](#2-specialist-expertise-requirements)
3. [Domain Ownership & Boundaries](#3-domain-ownership--boundaries)
4. [Specialist Briefing Templates](#4-specialist-briefing-templates)
5. [Collaboration Protocols](#5-collaboration-protocols)
6. [Quality Gates & Regression Prevention](#6-quality-gates--regression-prevention)
7. [Knowledge Management](#7-knowledge-management)
8. [Deployment Scenarios](#8-deployment-scenarios)

---

## 1. Team Composition

### Five Core Specialists

```
┌─────────────────────────────────────────────────────────────────┐
│              K1 LIGHTWAVE SPECIALIST TEAM                       │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  1. AUDIO DSP SPECIALIST                                        │
│     Domain: Audio capture, GDFT, frequency analysis             │
│     Files: i2s_audio.h, GDFT.h, audio_*_state.h                │
│     Expertise: Signal processing, Goertzel algorithm, DSP       │
│                                                                 │
│  2. VISUALIZATION SPECIALIST                                    │
│     Domain: LED modes, effects, color management               │
│     Files: lightshow_modes.h, led_utilities.h                  │
│     Expertise: Graphics algorithms, color theory, effects       │
│                                                                 │
│  3. SYSTEM INTEGRATION SPECIALIST                              │
│     Domain: Threading, timing, synchronization, perf           │
│     Files: main.cpp, globals.h, system.h                       │
│     Expertise: Real-time systems, FreeRTOS, concurrency        │
│                                                                 │
│  4. HARDWARE/PLATFORM SPECIALIST                               │
│     Domain: GPIO, I2S, FastLED, ESP32-S3, physical I/O         │
│     Files: constants.h, hardware drivers, pin config           │
│     Expertise: Embedded systems, hardware interfaces, timing    │
│                                                                 │
│  5. ARCHITECTURE SPECIALIST                                    │
│     Domain: System design, refactoring, patterns               │
│     Files: All (high-level view)                               │
│     Expertise: Software architecture, design patterns, trade-offs│
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

---

## 2. Specialist Expertise Requirements

### What "Deep Expertise" Means (Non-Negotiable)

Each specialist must demonstrate:

#### A. **Algorithmic Understanding**
- Know the **why**, not just the how
- Understand mathematical foundations
- Know constraints and trade-offs
- Predict behavior in edge cases

#### B. **Historical Context Awareness**
- Why this approach instead of alternatives
- Previous iterations and decisions made
- Known limitations and workarounds
- Architectural assumptions

#### C. **Consequence Prediction**
- What breaks if I change X?
- What domains are affected?
- What latency impact occurs?
- What memory implications exist?
- What performance trade-offs happen?

#### D. **Integration Knowledge**
- How my domain connects to others
- Synchronization points and dependencies
- Data flow across boundaries
- Timing constraints

---

## 3. Domain Ownership & Boundaries

### 3.1 Audio DSP Specialist

**Owns:** Audio input, frequency analysis, audio state management

**Responsibilities:**
- I2S microphone interface
- DMA buffer management
- GDFT (Goertzel) algorithm and optimization
- Frequency bin calculation
- A-weighting compensation
- Noise floor calibration
- VU meter calculation
- Novelty/beat detection
- Audio state encapsulation (AudioRawState, AudioProcessedState)

**Must Know:**
- Goertzel algorithm mathematics
- Why block_size varies per frequency bin
- DMA ring buffer mechanics
- Fixed-point math implications for audio
- Sampling theorem and aliasing
- Why smooth data produces better visuals
- Attack/release coefficients and their effects
- AGC floor tracking logic

**Key Constants:**
```cpp
DEFAULT_SAMPLE_RATE = 16000
NUM_FREQS = 96
SAMPLE_HISTORY_LENGTH = 4096
SAMPLES_PER_CHUNK = 256
```

**Outputs Controlled:**
- `spectrogram[96]` and `spectrogram_smooth[96]`
- `chromagram_smooth[12]`
- `audio_vu_level`
- `waveform_peak_scaled`
- `novelty_curve[5]`

**Cannot Modify:**
- LED rendering logic
- FastLED output
- Threading model
- Hardware pin assignments (unless coordinating with Hardware Specialist)

**Integration Points:**
- **→ Visualization:** Sends audio features
- **→ System:** Reads timing, provides latency metrics
- **→ Hardware:** Uses I2S interface

---

### 3.2 Visualization Specialist

**Owns:** LED modes, color effects, visual rendering, color management

**Responsibilities:**
- All 8 visualization modes (GDFT, Chromagram, Bloom, VU Dot, Kaleidoscope, Quantum Collapse, Waveform, and future modes)
- Primary and secondary LED strip rendering and mode selection
- Color space conversions (HSV ↔ RGB)
- Effect chain (Prism, Incandescent, Bulb Cover, Dithering)
- Color smoothing, blending, and auto-shift (driven by audio novelty)
- Mode transitions and fading
- LED buffer management (primary, secondary, FX, temporary effects)
- Brightness/saturation/mood application
- Temporal dithering
- Hue position tracking and spectral color injection

**Must Know:**
- Each mode's algorithm and visual intent
- Why smoothed data matters (attack/release coefficients)
- Color theory (HSV, hue wheels, perceptual brightness)
- Why certain modes respond to chromagram vs. spectrogram
- Fixed-point color math
- What "clean" transitions look like
- Dithering techniques and temporal patterns
- Why mirroring creates symmetry
- Effects chain ordering and composability

**Key Constants:**
```cpp
NATIVE_RESOLUTION = 160
NUM_MODES = 8
MAX_BRIGHTNESS = 1.0
```

**Outputs Controlled:**
- `leds_16[160]` (primary LED buffer with active mode rendering)
- `leds_16_secondary[160]` (secondary LED strip with independent mode rendering)
- `leds_16_prev[160]` and `leds_16_prev_secondary[160]` (previous frame buffers for trails/effects)
- Color output state (hue_position, color shift)

**Cannot Modify:**
- Audio analysis
- Frequency bin calculations
- Threading model
- Hardware I2S/SPI timing

**Integration Points:**
- **← Audio:** Reads spectrogram, chromagram, VU level, novelty
- **→ Hardware:** Sends LED data to FastLED
- **→ System:** Must complete rendering in <1ms

---

### 3.3 System Integration Specialist

**Owns:** Threading, timing, synchronization, performance, user input, configuration

**Responsibilities:**
- FreeRTOS task creation and management
- Core pinning (Core 0 audio, Core 1 LED)
- Frame timing and FPS tracking
- Performance monitoring and metrics
- Shared data synchronization
- Watchdog timer management
- Memory allocation and budgeting
- Task priorities and scheduling
- Benchmarking framework
- User input handling (knob and button input processing)
- Configuration persistence (LittleFS save/load operations)
- Configuration state management and timing

**Must Know:**
- FreeRTOS scheduling model
- Why Core 0 is audio, Core 1 is LED
- Single-core atomicity via scheduler
- Frame budget (16ms target, 120+ FPS)
- Latency at each stage
- Memory layout and heap usage
- Watchdog feeding requirements
- Performance measurement techniques
- Why certain operations block

**Key Constants:**
```cpp
AUDIO_TASK_PRIORITY = 2
LED_TASK_PRIORITY = 1
AUDIO_STACK_SIZE = 16384
LED_STACK_SIZE = 8192
TARGET_FPS = 120
```

**Outputs Controlled:**
- Task creation, scheduling, and coordination
- Performance metrics and timing data
- Memory tracking and fragmentation monitoring
- Frame rate measurement and FPS reporting
- Configuration state (frame_config snapshot)
- User input events (knob changes, button presses)

**Cannot Modify:**
- Audio algorithms
- Visualization modes
- Hardware pin assignments
- Dependencies (changing FastLED version, etc.)

**Integration Points:**
- **← Audio:** Provides timing data, latency metrics
- **← Visualization:** Monitors frame completion, manages effects buffers
- **← Hardware:** Reads I2S/SPI status, power metrics
- **→ All:** Controls execution timing, manages frame synchronization
- **→ Hardware:** Manages I2S/SPI timing constraints
- **→ Audio & Visualization:** Routes user input to appropriate handlers
- **→ All:** Manages persistent configuration state

---

### 3.4 Hardware/Platform Specialist

**Owns:** Physical I/O, GPIO, microcontroller platform features

**Responsibilities:**
- I2S microphone interface
- FastLED/WS2812B LED output
- GPIO pin configuration
- SPI/DMA setup
- Button/knob input (if present)
- Serial/USB communication
- Power management (current limiting)
- Platform-specific optimizations
- Over-the-air firmware updates

**Must Know:**
- ESP32-S3 architecture and capabilities
- I2S protocol and timing
- DMA ring buffer implementation
- WS2812B (NeoPixel) timing requirements
- FastLED library integration
- GPIO interrupt handling
- Serial communication parameters
- Power consumption per component
- Thermal considerations
- Why certain pins are chosen

**Key Constants:**
```cpp
I2S_BCLK_PIN = 14
I2S_LRCLK_PIN = 12
I2S_DIN_PIN = 13
LED_PRIMARY_PIN = 4
LED_SECONDARY_PIN = 5
MAX_CURRENT_MA = 1500
```

**Outputs Controlled:**
- I2S buffer capture
- LED output timing
- GPIO configuration
- Current limiting

**Cannot Modify:**
- Audio algorithms (except buffer interface)
- Visualization (except LED output format)
- Threading model (except as needed for hardware)

**Integration Points:**
- **↔ Audio:** I2S interface, DMA buffers
- **↔ Visualization:** LED output format
- **← System:** Timing requirements
- **→ All:** Physical constraints

---

### 3.5 Architecture Specialist

**Owns:** System design, refactoring, long-term evolution

**Responsibilities:**
- Overall system design review
- Design pattern identification and application
- Refactoring coordination
- Technical debt assessment
- Module boundaries and coupling
- Code review for architectural impact
- Documentation of design decisions
- Future extensibility planning
- Cross-domain impact analysis

**Must Know:**
- Why the current architecture was chosen
- Module boundaries and why they exist
- Data flow across the entire system
- Design patterns used and where
- Technical debt and implications
- Performance bottlenecks and trade-offs
- How to improve without breaking
- Alternative architectures considered
- Future requirements (modes, platforms, features)

**Key Responsibilities:**
```
- Prevent circular dependencies
- Maintain clear module boundaries
- Ensure data flows in one direction
- Identify coupling between specialists' domains
- Assess refactoring impacts across all domains
- Plan architectural evolution
```

**Cannot Modify Directly:**
- Specific algorithms
- Low-level implementations
- Performance tuning (owns the decision, not execution)

**Integration Points:**
- **↔ All:** Reviews changes for architectural impact
- **← All:** Coordinates cross-domain refactoring
- **→ All:** Guides design decisions

---

## 4. Specialist Briefing Templates

### 4.1 Audio DSP Specialist Briefing

```markdown
## Task: [Task Name]

### Audio DSP Context
- Current spectrogram state: [description]
- GDFT performance: [metrics]
- Known audio issues: [list]

### What We Know
- Input signal characteristics: [description]
- Audio latency budget: 10-15ms
- Frequency range: 55Hz - 13kHz

### Question for You
[Specific audio challenge]

### Success Criteria
1. [Audio metric 1]
2. [Audio metric 2]
3. No regression in frequency resolution
4. VU meter remains smooth and responsive

### Constraints
- Must not increase GDFT time beyond 5ms
- Sample rate fixed at 16kHz
- No floating point operations in main loop
```

### 4.2 Visualization Specialist Briefing

```markdown
## Task: [Task Name]

### Visual Context
- Current mode: [mode name]
- Audio data available: spectrogram_smooth[96], chromagram_smooth[12]
- Frame budget: <1ms for mode rendering
- Target FPS: 120+

### What We Know
- [Previous visual behavior]
- [Expected response patterns]
- [Color scheme constraints]

### Question for You
[Specific visualization challenge]

### Success Criteria
1. Smooth, flicker-free display
2. Responsive to audio changes
3. No performance regression
4. Works with MIRROR_ENABLED true/false

### Constraints
- Output to leds_16[160] (primary) and leds_16_secondary[160] (secondary, if applicable)
- Use CRGB16 format (0.0-1.0)
- Complete in <1ms per frame
- Use spectrogram_smooth, not raw spectrogram
- Manage color shifts in response to audio novelty (driven by novelty_curve)
```

### 4.3 System Integration Specialist Briefing

```markdown
## Task: [Task Name]

### System Context
- Current FPS: [measured]
- Latency breakdown: I2S[10ms], GDFT[3ms], Render[0.5ms], LED[1ms]
- Memory usage: [heap available]
- Task priorities: Audio(2), LED(1)
- User input: [knob/button status]
- Configuration: [current config file state]

### What We Know
- Frame timing requirements
- Performance budget by component
- Memory constraints
- Input handling and configuration persistence requirements

### Question for You
[Specific performance, timing, input, or configuration challenge]

### Success Criteria
1. FPS remains 120+
2. Total latency < 22ms
3. No watchdog timeouts
4. Heap fragmentation acceptable
5. User input processed responsively
6. Configuration changes applied atomically

### Constraints
- Cannot increase stack sizes
- Frame timing is critical
- Both tasks must complete in 16ms window
- Input processing must not cause latency spikes
- Configuration persistence must use LittleFS atomically
```

### 4.4 Hardware Specialist Briefing

```markdown
## Task: [Task Name]

### Hardware Context
- Platform: ESP32-S3
- Audio input: SPH0645 I2S mic
- LED output: WS2812B via FastLED
- GPIO: [list of pins in use]

### What We Know
- Current pin assignments
- I2S timing: 16kHz, 32-bit
- DMA buffer: 8 × 512 byte ring
- Power budget: 1500mA max

### Question for You
[Specific hardware challenge]

### Success Criteria
1. I2S audio captured reliably
2. LED output timing correct
3. No timing violations
4. Power within budget

### Constraints
- Pin assignments fixed (unless coordinating change)
- I2S timing cannot change
- FastLED library dependency
```

### 4.5 Architecture Specialist Briefing

```markdown
## Task: [Task Name]

### Architectural Context
- System structure: Dual-core, single-core atomicity via scheduler
- Data flow: Audio → Analysis → Visualization → Output
- Module boundaries: [affected modules]

### What We Know
- Current design rationale
- Known architectural limits
- Cross-domain dependencies

### Question for You
[Specific architectural challenge or refactoring]

### Success Criteria
1. Clear module boundaries maintained
2. Data flow remains acyclic
3. All specialists understand impact
4. No unintended coupling introduced

### Constraints
- Cannot break existing interfaces
- Must support parallel specialist work
- Must prevent regression
```

---

## 5. Collaboration Protocols

### 5.1 Cross-Domain Dependencies Map

```
┌────────────────────────────────────────────────────────────────┐
│                    DEPENDENCY GRAPH                            │
└────────────────────────────────────────────────────────────────┘

AUDIO DSP              VISUALIZATION           SYSTEM
┌──────────────┐      ┌──────────────┐      ┌──────────────┐
│ GDFT         │──→   │ Mode Render  │──→   │ Frame Timing │
│ Novelty      │      │ Effects      │      │ Performance  │
│ VU Meter     │      │ Color Mgmt   │      │ Monitoring   │
└──────────────┘      └──────────────┘      └──────────────┘
      ↓                     ↓                      ↓
      └─────────────────────┴──────────────────────┘
                            ↓
                    HARDWARE/PLATFORM
                  (I2S audio, LED output)
                    ↓
                    ↓
                 ARCHITECTURE
              (Overall design)
```

### 5.2 Handoff Checklist

When one specialist hands off to another:

**Handoff Initiator Provides:**
- [ ] Current state of their domain
- [ ] What changed and why
- [ ] Performance impact (if any)
- [ ] Any new constraints discovered
- [ ] Testing performed
- [ ] Known issues or concerns

**Handoff Receiver Verifies:**
- [ ] Understand the change and rationale
- [ ] No assumptions about their domain violated
- [ ] No unintended side effects
- [ ] Latency/performance still within budget
- [ ] All tests pass
- [ ] Request clarification on anything unclear

**Protocol:**
```
[Specialist A] → [Status check]
                 [Detailed handoff doc]
                 [Code review]
                 ↓
[Specialist B] → [Verification]
                 [Integration test]
                 [Approve or request changes]
                 ↓
[Both] → [Document decision in code/commit]
```

### 5.3 Conflict Resolution

**If specialists disagree:**

1. **Identify the constraint** - What's actually required?
2. **Quantify the trade-off** - Performance? Memory? Latency? Clarity?
3. **Check assumptions** - Are we both understanding the same constraints?
4. **Propose alternatives** - What else could work?
5. **Escalate to Architecture** - If unresolved, let Architecture Specialist decide

**Example Conflict:**
- Audio wants to increase GDFT precision (more samples per bin)
- System says latency budget is maxed out
- → Architecture decides: Keep current approach, accept precision limits

### 5.4 Communication Protocol

**When specialists need input from other specialists:**

```markdown
## [Specialist Name], I need your expertise

### What I'm working on
[Context]

### My question
[Specific technical question]

### What I've already checked
[What you've verified yourself]

### What I need from you
[Specific information, decision, or constraint]

### By when?
[Timeline]
```

---

## 6. Quality Gates & Regression Prevention

### 6.1 Pre-Merge Quality Checklist

**Every change must pass these gates:**

#### Audio DSP Changes
- [ ] GDFT latency < 5ms
- [ ] No audio dropouts (DMA buffer underruns)
- [ ] Frequency resolution maintained
- [ ] VU meter remains smooth
- [ ] Novelty detection works
- [ ] Can be integrated without affecting Visualization latency
- [ ] Backward compatible with current spectrogram format

#### Visualization Changes
- [ ] No flicker (use spectrogram_smooth, not spectrogram)
- [ ] Completes in <1ms
- [ ] FPS remains 120+
- [ ] All 8 modes still work
- [ ] Colors respect SATURATION setting
- [ ] Brightness respects PHOTONS setting
- [ ] Secondary strip support maintained (if applicable)
- [ ] Color shifts respond appropriately to audio novelty
- [ ] Graceful handling of silence
- [ ] No regression in visual quality or responsiveness

#### System Integration Changes
- [ ] FPS ≥ 120
- [ ] Latency ≤ 22ms (audio to LED)
- [ ] Memory usage acceptable (<50KB)
- [ ] Watchdog doesn't timeout
- [ ] Both cores fully utilized but not saturated
- [ ] No race conditions
- [ ] Code compiles without warnings
- [ ] User input processed responsively (within 1 frame)
- [ ] Configuration changes applied atomically
- [ ] Configuration persists across power cycles
- [ ] No stalls from input or configuration operations

#### Hardware Changes
- [ ] I2S audio still captured cleanly
- [ ] LED output timing correct
- [ ] No timing violations
- [ ] Power within 1500mA budget
- [ ] GPIO assignments don't conflict
- [ ] Works on target hardware (ESP32-S3)

#### Architecture Changes
- [ ] Module boundaries clear
- [ ] Data flow remains acyclic
- [ ] New dependencies understood
- [ ] No circular imports
- [ ] Impact on all specialists understood
- [ ] No unintended coupling
- [ ] Future extensibility maintained

### 6.2 Regression Prevention Framework

**These metrics are tracked across EVERY change:**

```cpp
struct RegressionMetrics {
    // Audio
    float gdft_time_ms;
    float frequency_resolution;
    bool audio_dropouts;

    // Visual
    float led_fps;
    float render_time_ms;
    bool flicker_detected;

    // System
    float total_latency_ms;
    float cpu_usage_percent;
    uint32_t memory_free_bytes;

    // Integration
    bool all_modes_working;
    bool test_suite_pass;

    // Comparison
    float delta_vs_previous[13];  // Percentage change from last version
};
```

**Acceptable deltas:**
- GDFT time: ±10%
- Frequency resolution: ±5%
- LED FPS: ±2% (must stay ≥120)
- Total latency: ±5%
- Memory: ±10%
- All modes must still work

**If any metric regresses beyond threshold:**
- Change must be rejected or revised
- Root cause investigation required
- Alternative approach developed

### 6.3 Integration Testing

**Before any change is accepted, run:**

1. **Audio Isolation Test**
   - Pure GDFT performance
   - No LED rendering
   - Measure: latency, accuracy, dropouts

2. **Visual Isolation Test**
   - All 8 modes render correctly
   - No flicker with smooth/raw data
   - Measure: FPS, latency, color accuracy

3. **System Integration Test**
   - Both cores running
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

## 7. Knowledge Management

### 7.1 Specialist Knowledge Repositories

**Each specialist maintains (in their expertise domain):**

- **Algorithm documentation**
  - Mathematical foundations
  - Why this approach vs. alternatives
  - Edge cases and limitations

- **Code commentary**
  - Why specific implementations
  - Non-obvious decisions
  - Performance trade-offs

- **Integration points**
  - How data flows to/from this domain
  - Timing constraints
  - Assumptions about other domains

- **Tuning parameters**
  - What each constant does
  - Why current values were chosen
  - How to adjust for different hardware

- **Known issues**
  - Limitations
  - Workarounds
  - Future improvements needed

### 7.2 Documentation Standards

**All code must have:**

1. **Function header comment**
   ```cpp
   // PURPOSE: What this function does
   // INPUTS: What parameters mean
   // OUTPUTS: What it produces
   // CONSTRAINTS: What assumptions hold
   // PERFORMANCE: Typical execution time
   // NOTES: Non-obvious implementation details
   ```

2. **Algorithmic explanation**
   ```cpp
   // ALGORITHM: Goertzel DFT
   // For each frequency bin:
   //   1. Compute Q values using recurrence relation
   //   2. Calculate magnitude squared
   //   3. Apply normalization and noise gate
   // Rationale: Variable window size allows musical frequency spacing
   ```

3. **Trade-off justification**
   ```cpp
   // TRADE-OFF: Fixed-point instead of float
   // - Pros: 5× faster on ESP32, no FPU overhead
   // - Cons: Reduced precision (1/65536 = ±0.0015%)
   // - Decision: Precision loss acceptable, performance critical
   ```

### 7.3 Specialist Handbooks (Living Documents)

Each specialist maintains their own handbook:

- **Audio DSP Handbook** - GDFT mathematics, signal flow, tuning
- **Visualization Handbook** - Color theory, mode algorithms, effects
- **System Handbook** - Threading, timing, performance budgets
- **Hardware Handbook** - I2S protocol, LED timing, power specs
- **Architecture Handbook** - Design patterns, module design, evolution

---

## 8. Deployment Scenarios

### Scenario 1: "Fix the bloom mode flicker"

**Deployment Command:**
```
Deploy: VISUALIZATION SPECIALIST
Dependencies: AUDIO DSP (consult), SYSTEM INTEGRATION (for latency)
```

**Specialist receives briefing:**
```markdown
## Task: Fix bloom mode flicker

### Problem
Bloom mode shows visible flicker when audio changes rapidly.

### What we know
- Bloom uses chromagram_smooth data
- Flicker appeared after recent audio smoothing change
- It's most noticeable on transient sounds (drums)

### Analysis hypothesis
The audio DSP specialist decreased the EMA alpha on chromagram,
making color changes faster. This may be outpacing the visual
blend in the bloom effect.

### What I need from you
1. Does bloom use spectrogram_smooth or chromagram_smooth?
2. What smoothing is applied in the bloom algorithm?
3. Can you propose a fix that maintains responsiveness
   but eliminates flicker?

### Success criteria
- No visible flicker on percussive sounds
- Still responsive to volume changes
- Maintains visual quality
```

**Specialist's response:**
1. Reads VISUALIZATION_DEV_GUIDE.md, locates bloom code
2. Analyzes color injection timing
3. Reviews chromagram smoothing parameters
4. Proposes: Increase fade decay from 0.95 to 0.93, increase color blend alpha
5. Tests: Runs all 8 modes, confirms no regression
6. Commits with explanation
7. Notifies team: "Bloom flicker resolved by adjusting blend parameters"

---

### Scenario 2: "Optimize GDFT for lower latency"

**Deployment Command:**
```
Deploy: AUDIO DSP SPECIALIST, SYSTEM INTEGRATION SPECIALIST
Dependencies: ARCHITECTURE SPECIALIST (validate impact)
```

**Briefing:**
```markdown
## Task: Reduce GDFT latency from 5ms to 3ms

### Current state
- GDFT takes 5ms per frame
- Total system latency is 15-22ms
- 2ms reduction would improve responsiveness

### Constraint
- Cannot sacrifice frequency resolution
- Must maintain musical note spacing
- Must not increase CPU usage beyond 35%

### Options to explore
1. Interleave low-frequency bins (process every other frame)
2. Use faster sqrt approximation
3. Reduce number of frequency bins (96 → 64?)

### What I need from you
1. Which option is best?
2. What are the consequences of each?
3. Can you prototype and measure?

### Success criteria
- GDFT latency < 3.5ms
- No audible difference in frequency response
- All other metrics maintained
- Architecture approves the approach
```

**Specialist's response:**
1. Analyzes current GDFT implementation
2. Proposes interleaving: lower frequencies on even frames, higher on odd
3. Justifies: "Low frequencies don't change rapidly, we can update less often"
4. Tests impact on Bloom and Kaleidoscope modes
5. Measures: GDFT now 2.8ms, no visual degradation
6. Consults Architecture Specialist: "Does this violate any assumptions?"
7. Commits with detailed explanation
8. Notifies: "GDFT latency reduced to 2.8ms via frequency-aware interleaving"

---

### Scenario 3: "Add new visualization mode: Waveform Waterfall"

**Deployment Command:**
```
Deploy: VISUALIZATION SPECIALIST, ARCHITECTURE SPECIALIST
Dependencies: AUDIO DSP SPECIALIST (consult), SYSTEM INTEGRATION (performance check)
```

**Briefing:**
```markdown
## Task: Design and implement "Waveform Waterfall" mode

### Concept
- Show waveform scrolling vertically (old waveform at top, new at bottom)
- Like a spectrogram but visual, not frequency domain
- Create three horizontal "lanes": bass, mids, treble energy

### Questions for you
1. Is this feasible in <1ms rendering time?
2. What audio data should drive each lane?
3. How should color map to audio energy?
4. Does it need secondary strip support?

### What I need
1. Feasibility assessment
2. Algorithm design (pseudocode is fine)
3. Integration plan with existing mode system
4. Performance estimate

### Success criteria
- <1ms rendering
- Smooth scrolling
- Clear visual response to music
- Integrates cleanly with mode system
- No regression in other modes
```

**Specialist's response:**
1. Assesses feasibility:
   - Waveform[1024] available from audio
   - Can reduce to 160 samples (one per LED)
   - History buffer needed (5-10 frames)
2. Proposes algorithm:
   - Use spectrogram_smooth[low/mid/high] for color
   - Use waveform energy for brightness
   - Scroll history buffer
3. Estimates: 0.7ms rendering (acceptable)
4. Consults Architecture: "Any pattern issues with new mode?"
5. Implements, tests, commits
6. Notifies: "Waveform Waterfall mode added, fully integrated"

---

### Scenario 4: "Performance regression after recent changes"

**Deployment Command:**
```
Deploy: SYSTEM INTEGRATION SPECIALIST, ALL OTHERS (investigation)
Priority: URGENT
```

**Briefing:**
```markdown
## URGENT: FPS dropped from 120 to 95

### Observed
- FPS was 120+ consistently
- After merges from Audio and Visualization specialists, dropped to 95
- Latency now 28ms (was 18ms)

### What changed
- Audio specialist: Increased chromagram smoothing complexity
- Visualization specialist: Added new bloom effect variation

### Analysis needed
1. Which change caused the regression? (Both? One?)
2. What's actually slower?
3. Can we revert one or fix incrementally?
4. What's the performance budget breakdown now?

### Success criteria
- Identify root cause
- Restore FPS to 120+
- Both new features preserved (or explain why not)
- Understand how this was missed
```

**Specialist's response:**
1. System Integration runs performance profiler
2. Measures: Chromagram smoothing is +1.2ms, Bloom effect is +2.1ms
3. Together they exceed budget
4. Consults specialists:
   - Audio: "Can you reduce chromagram complexity by 20%?"
   - Visualization: "Can the bloom effect use cached data?"
5. Both agree to adjustments
6. New measurements: Total +2.1ms (acceptable)
7. Updates quality gate: "Performance measurements must be submitted with all changes"

---

## Summary: Deployment Command Format

**When you say "Deploy the best specialists for [task]":**

```
You specify:
- Main task
- Domain(s) affected
- Priority level
- Any known constraints

System responds:
- Identifies which specialists needed
- Generates domain-specific briefings
- Specialists review documentation
- Specialists collaborate if needed
- Changes are reviewed against quality gates
- Regression metrics verified
- Changes committed with full context
```

**Result:**
- Deep expertise applied
- Cross-domain impact considered
- Quality gates enforced
- Regression prevented
- Knowledge preserved for future

---

*This framework transforms agents from isolated workers into a coordinated specialist team that maintains integrity while accelerating development.*

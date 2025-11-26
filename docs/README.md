# K1 Lightwave Documentation Suite

**A comprehensive knowledge system and specialist agent framework for the K1 Lightwave music visualization system.**

---

## 🔒 CRITICAL: Specification Authority

**All documentation is organized in a strict hierarchy to prevent drift:**

1. **[SPECIFICATION_LOCK.md](SPECIFICATION_LOCK.md)** ← **CANONICAL SOURCE OF TRUTH**
   - All performance targets, constants, and specifications are locked here
   - If any other doc contradicts this, the LOCK is authoritative
   - Changes to locked values require unanimous specialist approval

2. **[SPECIALIST_AGENT_TEAM.md](SPECIALIST_AGENT_TEAM.md)** ← Specialist framework structure
   - Derives from SPECIFICATION_LOCK
   - Must stay in sync with lock document

3. **[SPECIALIST_SYSTEM_PROMPTS.md](SPECIALIST_SYSTEM_PROMPTS.md)** ← Agent initialization
   - Derives from SPECIALIST_AGENT_TEAM
   - All prompts must reference lock document

4. **[TECHNICAL_AUDIT_REPORT.md](TECHNICAL_AUDIT_REPORT.md)** ← Detailed reference
   - Implements specifications from LOCK
   - Provides deep analysis

5. **[VISUALIZATION_DEV_GUIDE.md](VISUALIZATION_DEV_GUIDE.md)** ← Practical guide
   - Implements specifications from LOCK
   - Provides working code examples

6. **[AGENT_CONTEXT_BRIEF.md](AGENT_CONTEXT_BRIEF.md)** ← Quick reference
   - Summarizes LOCK for quick lookup

---

## Quick Start

### For Users Just Exploring the System

Start here:
1. [`AGENT_CONTEXT_BRIEF.md`](AGENT_CONTEXT_BRIEF.md) - 5-minute overview
2. [`VISUALIZATION_DEV_GUIDE.md`](VISUALIZATION_DEV_GUIDE.md) - How to modify modes

### For Deploying Specialist Agents

1. Read [`SPECIALIST_AGENT_TEAM.md`](SPECIALIST_AGENT_TEAM.md) - Team structure and protocols
2. Use the system prompts from [`SPECIALIST_SYSTEM_PROMPTS.md`](SPECIALIST_SYSTEM_PROMPTS.md)
3. Deploy: "Deploy [Specialist Name] for [task]"

### For Deep Technical Understanding

1. [`TECHNICAL_AUDIT_REPORT.md`](TECHNICAL_AUDIT_REPORT.md) - Complete system analysis
2. [`SPECIALIST_AGENT_TEAM.md`](SPECIALIST_AGENT_TEAM.md) - Domain boundaries and expertise
3. Source code with newly added documentation

---

## Documentation Files

### 0. SPECIFICATION_LOCK.md (Canonical Source of Truth)

**Purpose:** Single authoritative reference for all system specifications to prevent documentation drift

**Contains:**
- Hardware platform and dual-core execution model
- Audio processing pipeline (GDFT, I2S, analysis)
- LED output pipeline (160 LEDs, 8 modes, color management)
- System timing and performance targets (120+ FPS, 22ms latency)
- Key constants (locked and unchangeable without approval)
- Specialist domains and boundaries (5 specialists, non-overlapping)
- Data flow and integration points
- Quality gates for all changes
- Integration testing protocol
- File reference locks with line counts
- Change control and what is locked

**Read when:**
- Before making ANY changes to understand canonical specifications
- When resolving documentation conflicts
- To verify performance targets
- To understand locked constants and their constraints

**Critical Note:**
If ANY documentation contradicts SPECIFICATION_LOCK.md, the lock document is authoritative. Update the lock first, then update other docs.

---

### 1. TECHNICAL_AUDIT_REPORT.md (56 KB)

**Purpose:** Deep technical reference covering the entire system

**Contains:**
- Executive summary and system specifications
- Complete audio processing pipeline analysis
- Visual rendering pipeline analysis
- System integration and synchronization details
- Performance metrics and optimization techniques
- Technical debt assessment
- Mermaid architecture diagrams
- Comprehensive appendices

**Read when:** You need to understand how something works, performance troubleshooting, system design decisions

**Key sections:**
- Audio signal flow with detailed latency breakdown
- All 8 visualization modes explained
- Effects chain and color management
- Thread synchronization model
- Performance budgets and constraints

---

### 2. VISUALIZATION_DEV_GUIDE.md (18 KB)

**Purpose:** Practical developer guide for working on visualization modes

**Contains:**
- Essential mental model (data in, LEDs out)
- Common patterns and code snippets
- Existing modes explained in detail
- How to add a new mode (step-by-step)
- Debugging tips and common problems
- Variable reference with ranges and descriptions
- Code snippets library

**Read when:** Modifying bloom mode, waveform mode, or adding new visualizations

**Key sections:**
- LED buffer layout and CRGB16 color format
- Spectrogram vs spectrogram_smooth (critical!)
- Color creation with hsv()
- Gotchas and thread safety
- Testing checklist before commit

---

### 3. SPECIALIST_AGENT_TEAM.md (29 KB)

**Purpose:** Framework for organizing AI agents as specialist teams

**Contains:**
- Team composition (5 specialist roles)
- Expertise requirements (algorithmic understanding, context, consequences)
- Domain ownership and boundaries (detailed for each specialist)
- Collaboration protocols (handoffs, conflict resolution)
- Quality gates and regression prevention
- Knowledge management standards
- Real-world deployment scenarios

**Read when:** Setting up specialist agents, understanding system boundaries, designing tasks

**Key sections:**
- Each specialist's domain, responsibilities, and cannot-modify list
- Specialization requirements (what "deep expertise" means)
- Cross-domain dependencies map
- Integration testing procedures
- Risk assessment and regression prevention

---

### 4. SPECIALIST_SYSTEM_PROMPTS.md (30 KB)

**Purpose:** Ready-to-use system prompts for deploying specialist agents

**Contains:**
- Complete system prompt for Audio DSP Specialist
- Complete system prompt for Visualization Specialist
- Complete system prompt for System Integration Specialist
- Complete system prompt for Hardware/Platform Specialist
- Complete system prompt for Architecture Specialist

**Each prompt includes:**
- Domain ownership and responsibilities
- Deep expertise requirements (algorithmic understanding, integration knowledge)
- Key files and constants
- Performance targets
- What they can/cannot modify
- Collaboration guidelines
- Quality gates

**Use when:** Initializing new specialist agents for tasks

**Example deployment:**
```
"Deploy Visualization Specialist for: Fix bloom mode flicker
Use system prompt from SPECIALIST_SYSTEM_PROMPTS.md:Visualization Specialist section"
```

---

### 5. AGENT_CONTEXT_BRIEF.md (5.6 KB)

**Purpose:** Quick reference for getting oriented fast

**Contains:**
- System summary in 2 sentences
- Architecture at a glance
- Key files and their purposes
- Data available to modes
- Output buffer format
- Common operations with code
- 8 visualization modes quick reference
- Mode implementation template
- Common bugs and fixes
- Performance rules

**Read when:** You have 5 minutes and need context

**Best for:** Quick answers before diving deeper

---

## The Five Specialist Roles

### 1. Audio DSP Specialist
**Domain:** Audio capture, frequency analysis (GDFT), audio state
**Files:** `i2s_audio.h`, `GDFT.h`, `audio_*_state.h`
**Expertise:** Signal processing, Goertzel algorithm, DSP mathematics
**Performance:** GDFT < 5ms, total audio pipeline < 15ms

### 2. Visualization Specialist
**Domain:** LED modes, effects, color management
**Files:** `lightshow_modes.h`, `led_utilities.h`
**Expertise:** Graphics algorithms, color theory, effects design
**Performance:** Mode rendering < 1ms, 8 modes supported

### 3. System Integration Specialist
**Domain:** Threading, timing, synchronization, performance
**Files:** `main.cpp`, `globals.h`, `system.h`
**Expertise:** Real-time systems, FreeRTOS, concurrency
**Performance:** FPS ≥ 120, latency ≤ 22ms

### 4. Hardware/Platform Specialist
**Domain:** GPIO, I2S, FastLED, ESP32-S3
**Files:** `constants.h`, hardware drivers
**Expertise:** Embedded systems, hardware interfaces, timing
**Performance:** I2S reliable, LED output correct, power < 1500mA

### 5. Architecture Specialist
**Domain:** System design, refactoring, patterns, evolution
**Files:** All files (high-level oversight)
**Expertise:** Software architecture, design patterns, trade-offs
**Responsibility:** Prevent regression, maintain clarity, guide evolution

---

## Deployment Model

### Simple: "Deploy the Best Specialists for [Task]"

**What happens:**
1. Task is analyzed for domain requirements
2. Relevant specialists are identified
3. Each specialist receives domain-specific briefing
4. Specialists collaborate if needed
5. Quality gates are enforced
6. Changes are integrated safely

**Example tasks:**

```
"Deploy Visualization Specialist for: Fix flickering in bloom mode"
→ Briefing includes: current code, audio data available, performance constraints
→ Specialist reviews VISUALIZATION_DEV_GUIDE.md and source
→ Specialist proposes fix
→ Quality gates verified (no flicker, <1ms render, FPS ≥120)
→ Commit with explanation

"Deploy Audio DSP Specialist + System Integration Specialist for:
  Reduce GDFT latency from 5ms to 3ms"
→ Both specialists receive briefings
→ DSP specialist proposes algorithm optimization
→ System specialist measures latency impact
→ Both verify no regression in other domains
→ Commit with detailed explanation

"Deploy Architecture Specialist for: Add new visualization mode"
→ Architecture validates design against system patterns
→ Ensures no circular dependencies
→ Guides cross-domain coordination
→ Approves design before implementation
```

---

## Quality Assurance Framework

### Regression Prevention

Every change must pass domain-specific quality gates:

**Audio DSP Changes:**
- GDFT latency < 5ms
- No audio dropouts
- Frequency resolution maintained
- Integration doesn't break Visualization

**Visualization Changes:**
- No flicker (use spectrogram_smooth!)
- Completes in <1ms
- FPS remains ≥120
- All 8 modes still work

**System Changes:**
- FPS ≥ 120
- Latency ≤ 22ms
- No watchdog timeouts
- Memory acceptable

**Hardware Changes:**
- I2S captures cleanly
- LED timing correct
- Power within budget
- No conflicts

**Architecture Changes:**
- Module boundaries clear
- Data flow acyclic
- No unintended coupling
- Impact understood

### Performance Metrics Tracked

```cpp
struct RegressionMetrics {
    float gdft_time_ms;              // GDFT performance
    float led_fps;                   // Render frame rate
    float render_time_ms;            // Mode rendering time
    float total_latency_ms;          // Audio → LED
    float cpu_usage_percent;         // Utilization
    uint32_t memory_free_bytes;      // Available heap
    float delta_vs_previous[13];     // Percentage changes
};
```

**Acceptable deltas:** ±10% for most metrics, ±2% for FPS (must stay ≥120)

---

## Knowledge Management

### What Each Specialist Documents

1. **Algorithm documentation** - Math, why this approach, edge cases
2. **Code commentary** - Why specific implementations, trade-offs
3. **Integration points** - How data flows, timing constraints
4. **Tuning parameters** - What each constant does, how to adjust
5. **Known issues** - Limitations, workarounds, future improvements

### Documentation Standards

Every function has:
```cpp
// PURPOSE: What this does
// INPUTS: Parameter meanings
// OUTPUTS: What it produces
// CONSTRAINTS: What assumptions hold
// PERFORMANCE: Typical execution time
// NOTES: Non-obvious details
```

---

## Architecture Overview

### Data Flow

```
I2S Microphone (16kHz)
    ↓
Audio Capture (Core 0)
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
        ↓
    FastLED Output
        ↓
    WS2812B LEDs (160 pixels)
```

### Threading Model

- **Core 0:** Audio processing (higher priority, timing critical)
- **Core 1:** LED rendering (lower priority)
- **Synchronization:** Single-core atomicity via FreeRTOS scheduler
- **Data flow:** Unidirectional (Audio → Visualization, no feedback)

---

## Key Design Decisions

| Decision | Rationale | Trade-off |
|----------|-----------|-----------|
| Goertzel over FFT | Custom frequency spacing for musicality | Slightly more complex than FFT |
| Fixed-point math | 5× faster on ESP32 without FPU | Reduced precision (acceptable) |
| No mutexes | Single-core atomicity via scheduler | Requires careful understanding |
| Frame-based timing | Predictable latency | No event-driven flexibility |
| Dual-core split | Distributes workload evenly | Requires synchronization protocol |
| 96 frequency bins | Musical note spacing (88-key piano) | Uses 4KB buffer per frame |

---

## Performance Budget

| Component | Time | % of 16ms Frame |
|-----------|------|-----------------|
| I2S Read | 10ms | 62% (timeout) |
| GDFT Computation | 2-5ms | 12-31% |
| VU/Novelty | 0.2ms | 1% |
| Mode Rendering | 0.5-1.0ms | 3-6% |
| Effects Chain | 0.3-0.5ms | 2-3% |
| FastLED Output | 1-2ms | 6-12% |
| **Total** | **13-18ms** | **81-112%** |
| **Overhead** | ~4ms | ~25% |
| **Measured FPS** | 86-120+ | Excellent |

**Note:** I2S read is blocking but acceptable because it's a timeout (data available or timeout happens). Total system latency 15-22ms is excellent for real-time music visualization.

---

## Troubleshooting Guide

### Performance Issues

**Symptom:** FPS dropped below 100
**Investigation:**
1. Run `PERF` command to get detailed metrics
2. Identify slow component (I2S, GDFT, render, etc.)
3. Deploy System Integration Specialist to profile
4. Work with responsible specialist to optimize

**Symptom:** Total latency exceeded 25ms
**Investigation:**
1. Check which component is slow
2. Audio pipeline: Check GDFT timing, smoothing parameters
3. LED pipeline: Check mode complexity, effects chain
4. Deploy specialists to optimize bottleneck

### Visual Issues

**Symptom:** Flickering in visualization
**Issue:** Usually using raw `spectrogram` instead of `spectrogram_smooth`
**Fix:** Use smooth data, check EMA coefficients
**Deploy:** Visualization Specialist

**Symptom:** Colors don't respond to music
**Issue:** Wrong data source or incorrect mapping
**Fix:** Verify chromagram vs spectrogram, check frequency ranges
**Deploy:** Visualization Specialist + Audio DSP Specialist

**Symptom:** Mode appears but is black/invisible
**Issue:** Brightness calculation returning 0, or color outside 0.0-1.0 range
**Fix:** Check color creation, clamp values, debug with temporary LEDs
**Deploy:** Visualization Specialist

### Audio Issues

**Symptom:** Audio capture failing/distorted
**Issue:** I2S timing, DMA buffer, microphone issue
**Fix:** Check pins, sample rate, DMA configuration
**Deploy:** Hardware/Platform Specialist

**Symptom:** GDFT accuracy poor
**Issue:** Window size wrong, coefficient calculation issue
**Fix:** Verify block_size calculation, check Goertzel state
**Deploy:** Audio DSP Specialist

---

## Future Evolution

### Potential Enhancements

1. **Extensible mode system** - Plugin architecture for custom modes
2. **Network synchronization** - Multi-unit coordination
3. **2D LED matrix support** - Not just strips
4. **Configurable frequencies** - User-defined frequency bins
5. **Real-time parameter control** - Network or local interface
6. **Recording and playback** - Save visualization sessions

### Known Limitations

- Single microphone (could support stereo)
- Fixed 96 frequencies (could be configurable)
- Local control only (no remote control)
- Linear LED strips only (no matrices)
- Pre-defined modes only (not user-extensible)

---

## Contributing

### For New Developers

1. Start with `AGENT_CONTEXT_BRIEF.md`
2. Pick your domain (Audio, Visualization, System, Hardware, Architecture)
3. Read your specialist system prompt from `SPECIALIST_SYSTEM_PROMPTS.md`
4. Read domain-specific guide (`VISUALIZATION_DEV_GUIDE.md` for visualization, etc.)
5. Review existing code in your domain
6. Make changes
7. Verify against quality gates
8. Request review from Architecture Specialist

### For Creating New Specialists

Use the specialist framework in `SPECIALIST_AGENT_TEAM.md`:
1. Define domain boundaries clearly
2. List responsibilities (what you own)
3. List constraints (what you don't own)
4. Define quality gates for your domain
5. Identify integration points
6. Create briefing templates
7. Test with real tasks

---

## Document Versioning

| File | Version | Updated | Status |
|------|---------|---------|--------|
| TECHNICAL_AUDIT_REPORT.md | 1.0 | Nov 27, 2025 | Complete |
| VISUALIZATION_DEV_GUIDE.md | 1.0 | Nov 27, 2025 | Complete |
| SPECIALIST_AGENT_TEAM.md | 1.0 | Nov 27, 2025 | Complete |
| SPECIALIST_SYSTEM_PROMPTS.md | 1.0 | Nov 27, 2025 | Complete |
| AGENT_CONTEXT_BRIEF.md | 1.0 | Nov 27, 2025 | Complete |
| README.md | 1.0 | Nov 27, 2025 | This file |

---

## Quick Links

### For Tasks

- **"Fix bloom mode"** → Read `VISUALIZATION_DEV_GUIDE.md`, deploy Visualization Specialist
- **"Optimize GDFT"** → Deploy Audio DSP + System Integration Specialists
- **"Add new mode"** → Deploy Visualization + Architecture Specialists
- **"Performance issue"** → Deploy System Integration Specialist first

### For Learning

- **"How does audio work?"** → `TECHNICAL_AUDIT_REPORT.md` section 3
- **"How do LED modes work?"** → `TECHNICAL_AUDIT_REPORT.md` section 4
- **"How is it threaded?"** → `TECHNICAL_AUDIT_REPORT.md` section 5
- **"What are the patterns?"** → `VISUALIZATION_DEV_GUIDE.md` section 3

### For Developers

- **Modifying code** → Start with `VISUALIZATION_DEV_GUIDE.md` or domain-specific guide
- **Deploying specialists** → Use `SPECIALIST_SYSTEM_PROMPTS.md`
- **Quality gates** → Check `SPECIALIST_AGENT_TEAM.md` section 6
- **Architecture questions** → Read `SPECIALIST_AGENT_TEAM.md` section 3.5

---

## Summary

This documentation suite provides:

1. **Complete technical understanding** - Every component explained with algorithms and trade-offs
2. **Practical development guides** - How to actually modify the system
3. **Specialist agent framework** - Deep expertise for each domain
4. **Quality assurance** - Regression prevention and performance gates
5. **Collaboration protocols** - How specialists work together
6. **Knowledge management** - How to document and preserve understanding

**Result:** A system that can be maintained, enhanced, and evolved by AI specialists who deeply understand every part and can work together without creating regressions.

---

*K1 Lightwave Documentation Suite - Built for understanding, built for scale, built for specialists.*

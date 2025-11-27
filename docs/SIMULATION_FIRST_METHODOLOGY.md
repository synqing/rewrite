# Simulation-First Development Methodology

## A Disciplined Approach to Embedded Systems Development

### Overview

This document codifies the methodology used to successfully diagnose and fix the K1 Lightwave audio system. The approach prioritizes **quantitative validation** over subjective assessment and **simulation before implementation** to de-risk changes.

**Core Principle**: Never commit code to hardware based on "looks good" - always have quantitative evidence that the change works.

---

## The Four-Phase Process

```
┌─────────────────────────────────────────────────────────────────────────┐
│                    SIMULATION-FIRST DEVELOPMENT                          │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                          │
│   ┌──────────┐    ┌──────────┐    ┌──────────┐    ┌──────────┐        │
│   │  PHASE 1 │───▶│  PHASE 2 │───▶│  PHASE 3 │───▶│  PHASE 4 │        │
│   │ DIAGNOSE │    │ SIMULATE │    │IMPLEMENT │    │ VALIDATE │        │
│   └──────────┘    └──────────┘    └──────────┘    └──────────┘        │
│                                                                          │
│   Understand      Test in         Code the        Prove it              │
│   the problem     Python          firmware        works                  │
│                                                                          │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## Phase 1: Diagnose

### Objective
Understand the problem deeply enough to reproduce it in simulation.

### Activities

1. **Capture Symptoms**
   - Exact error messages
   - Numeric values (not "it's low" but "it's 0.00")
   - Conditions when it occurs

2. **Trace the Code Path**
   - Find every function that touches the broken output
   - Map variable dependencies
   - Identify all interacting systems

3. **Identify Root Cause**
   - Not just what is broken, but WHY
   - Prove causation, not just correlation
   - Check if the design is fundamentally flawed vs just buggy

### Deliverables
- [ ] Problem statement with exact values
- [ ] Code path documentation
- [ ] Root cause hypothesis with evidence

### Example from K1 Lightwave

**Symptom Capture:**
```
waveform_peak_scaled: -0.79  (expected: 0.0-1.0)
audio_vu_level: 0.00         (expected: varies with music)
max_waveform_val: 168        (actual signal level)
SWEET_SPOT_MIN_LEVEL: 750    (calibrated threshold)
```

**Root Cause Identified:**
```cpp
// THE BUG: subtraction without lower bound
max_waveform_val = raw - SWEET_SPOT_MIN_LEVEL;
// When SWEET_SPOT_MIN_LEVEL (750) > raw (168), result is -582
```

---

## Phase 2: Simulate

### Objective
Test the proposed solution in a safe environment before touching hardware.

### Why Simulation?

| Risk | Without Simulation | With Simulation |
|------|-------------------|-----------------|
| Bad algorithm | Discover on hardware, may cause damage | Discover in Python, iterate quickly |
| Edge cases | May not think to test | Can systematically test all scenarios |
| Time constants | Trial and error on device | Tune parameters visually |
| Regression | May break other things | Test all scenarios simultaneously |

### Simulation Framework Structure

```python
# simulation/audio_agc_simulation.py

class SystemState:
    """All stateful variables from the real system"""
    adaptive_floor: float
    adaptive_ceiling: float
    # ... etc

def generate_signal(scenario: str, frame: int) -> tuple[float, float]:
    """Generate test signals for different scenarios"""
    # constant_music, silence_to_loud, bad_calibration, etc.

def process_frame(state: SystemState, raw: float, rms: float) -> SystemState:
    """EXACT PORT of the firmware algorithm"""
    # This must match the C++ implementation exactly

def run_scenario(scenario: str, duration_sec: float) -> Results:
    """Run simulation and collect metrics"""

def analyze_results(results: Results) -> HealthCheck:
    """Check for failures: negative values, zeros, convergence"""
```

### Test Scenarios to Include

| Category | Scenarios | Tests |
|----------|-----------|-------|
| **Normal Operation** | constant_music | Steady-state behavior |
| **Transitions** | silence_to_loud, loud_to_silence | Adaptation speed |
| **Edge Cases** | very_quiet, extreme_dynamic | Range limits |
| **Failure Modes** | bad_calibration | Recovery capability |
| **Transients** | spike_during_silence | Noise rejection |

### Deliverables
- [ ] Python simulation that matches firmware algorithm
- [ ] Test scenarios covering normal + edge cases
- [ ] Pass/fail criteria defined
- [ ] Visualization of system behavior
- [ ] All scenarios passing before proceeding

---

## Phase 3: Implement

### Objective
Translate the simulated solution into firmware code.

### Key Principles

1. **Match the Simulation Exactly**
   - Time constants should be identical
   - Same sanity bounds
   - Same order of operations

2. **Add Observability**
   - Create diagnostic commands
   - Add CSV logging capability
   - Make internal state visible

3. **Minimize Blast Radius**
   - Change only what's necessary
   - Don't refactor unrelated code
   - Keep changes reviewable

### Implementation Checklist

```
□ Algorithm matches simulation
□ Time constants match simulation
□ Sanity bounds match simulation
□ Diagnostic command added (e.g., audio_diag)
□ CSV logging command added (e.g., audio_log)
□ Code compiles without warnings
□ Commented with rationale for magic numbers
```

### Example: Matching Simulation to Firmware

**Simulation (Python):**
```python
if max_waveform_val_raw < s.adaptive_waveform_floor * 0.9:
    s.adaptive_waveform_floor = s.adaptive_waveform_floor * 0.9 + max_waveform_val_raw * 0.8 * 0.1
```

**Firmware (C++):**
```cpp
if (max_waveform_val_raw < adaptive_waveform_floor * 0.9f) {
    adaptive_waveform_floor = adaptive_waveform_floor * 0.9f + max_waveform_val_raw * 0.8f * 0.1f;
}
```

---

## Phase 4: Validate

### Objective
Prove the implementation works using real data from the actual hardware.

### Validation Pipeline

```
┌──────────────┐     ┌──────────────┐     ┌──────────────┐
│   Capture    │────▶│   Analyze    │────▶│   Report     │
│   (serial)   │     │   (Python)   │     │   (metrics)  │
└──────────────┘     └──────────────┘     └──────────────┘
     │                      │                     │
     ▼                      ▼                     ▼
  CSV file             Plots/graphs          Pass/Fail
```

### Data Capture

```bash
# capture_audio_log.py
python3 capture_audio_log.py 15 test_data.csv
```

**Requirements:**
- Sufficient duration (10-30 seconds minimum)
- Representative audio playing
- Capture all relevant metrics

### Analysis Script

```python
# analyze_audio_log.py
def generate_report(df):
    # Health checks
    negative_peaks = (df['peak_scaled'] < 0).sum()
    zero_vu = (df['vu_level'] == 0).sum()

    # Verdict
    if negative_peaks > 0:
        return "FAIL - Negative outputs detected"
    elif zero_vu > samples * 0.5:
        return "FAIL - VU stuck at zero"
    else:
        return "PASS - System operating normally"
```

### Acceptance Criteria

| Metric | Passing Criteria |
|--------|-----------------|
| Negative outputs | 0 |
| Zero VU rate | < 5% (during active audio) |
| Mean output | 0.3 - 0.7 (mid-range utilization) |
| Ceiling ratio | < 3x signal maximum |
| Transfer function | Linear (R² > 0.7) |

### Deliverables
- [ ] CSV data file from real device
- [ ] Time series plot showing behavior over time
- [ ] Transfer function plot showing linearity
- [ ] Distribution histogram
- [ ] Written health check report
- [ ] PASS verdict before merging

---

## Tools Required

### For Simulation (Phase 2)

```bash
pip install numpy matplotlib
```

### For Validation (Phase 4)

```bash
pip install numpy matplotlib pandas pyserial
```

### Directory Structure

```
project/
├── src/                    # Firmware source
├── simulation/
│   ├── venv/              # Python virtual environment
│   ├── *_simulation.py    # Simulation scripts
│   ├── capture_*.py       # Data capture scripts
│   ├── analyze_*.py       # Analysis scripts
│   └── plots/             # Generated visualizations
└── docs/
    └── *.md               # Documentation
```

---

## Anti-Patterns to Avoid

### 1. "Looks Good" Validation

**Wrong:**
> "I played some music and the LEDs seemed responsive, ship it!"

**Right:**
> "Captured 1,425 samples over 15 seconds. Zero negative values, mean output 0.603, transfer function linear. PASS."

### 2. Skipping Simulation

**Wrong:**
> "The fix is simple, just change this constant. No need to simulate."

**Right:**
> "Even simple changes can have unexpected interactions. Ran 8 simulation scenarios, all passed."

### 3. Inadequate Edge Case Testing

**Wrong:**
> "Works with normal music, done."

**Right:**
> "Tested: constant, transitions, quiet signals, loud spikes, bad calibration recovery."

### 4. Unmeasured Time Constants

**Wrong:**
> "I'll use 0.9 for the decay, seems about right."

**Right:**
> "0.995 = 26% decay/sec at 60fps. Simulation shows recovery from spike in ~4 seconds. Acceptable."

---

## When to Use This Methodology

### Always Use For:
- Changes to control systems (AGC, PID, adaptive algorithms)
- Changes affecting safety (motor control, power management)
- Changes to signal processing pipelines
- Any change with more than 2 interacting variables

### May Skip Simulation For:
- UI text changes
- Simple bug fixes with obvious solutions
- Changes with comprehensive unit test coverage
- Trivial refactoring

### Never Skip Validation For:
- Anything. Ever. Period.

---

## Summary

```
┌─────────────────────────────────────────────────────────────────┐
│                   THE GOLDEN RULE                                │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│   "If you can't measure it, you can't improve it."              │
│                                                                  │
│   - Simulate to understand behavior                              │
│   - Implement with observability                                 │
│   - Validate with quantitative data                             │
│   - Document for reproducibility                                │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

---

*This methodology was developed during the K1 Lightwave Adaptive Audio System implementation, November 2024.*

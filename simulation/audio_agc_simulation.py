#!/usr/bin/env python3
"""
K1 Lightwave Audio AGC System Simulation

This simulates ALL the adaptive/AGC systems in the audio pipeline to:
1. Verify they don't conflict
2. Test behavior across normal and edge cases
3. Validate the new adaptive tracking approach

Systems being simulated:
1. adaptive_waveform_floor/ceiling (NEW - i2s_audio.h:146-171)
2. adaptive_vu_floor/ceiling (NEW - i2s_audio.h:383-426)
3. max_waveform_val_follower (EXISTING - i2s_audio.h:190-201)
4. min_silent_level_tracker (EXISTING - i2s_audio.h:278-288, GDFT.h:257)
5. goertzel_max_value (EXISTING - GDFT.h:231-273)
6. noise_samples[] subtraction (EXISTING - GDFT.h:201-208)

Frame rate: ~120 FPS = 8.33ms per frame
"""

import numpy as np
import matplotlib.pyplot as plt
from dataclasses import dataclass
from typing import List, Tuple
import math

# Constants from the codebase
AGC_FLOOR_MIN_CLAMP_RAW = 10.0
AGC_FLOOR_MAX_CLAMP_RAW = 30000.0
AGC_FLOOR_MIN_CLAMP_SCALED = 0.5
AGC_FLOOR_MAX_CLAMP_SCALED = 100.0
AGC_FLOOR_SCALING_FACTOR = 0.01
AGC_FLOOR_INITIAL_RESET = 65535.0
AGC_FLOOR_RECOVERY_RATE = 50.0

SAMPLES_PER_CHUNK = 256
NUM_FREQS = 96
FPS = 120
FRAME_TIME_MS = 1000 / FPS


@dataclass
class AudioState:
    """Complete state of all AGC/adaptive systems"""
    # New adaptive systems (i2s_audio.h)
    adaptive_waveform_floor: float = 10.0
    adaptive_waveform_ceiling: float = 1000.0
    adaptive_vu_floor: float = 0.0
    adaptive_vu_ceiling: float = 1000.0

    # Existing systems
    max_waveform_val_follower: float = 1.0
    min_silent_level_tracker: float = AGC_FLOOR_INITIAL_RESET
    goertzel_max_value: float = 0.0001

    # Output values
    max_waveform_val: float = 0.0
    max_waveform_val_raw: float = 0.0
    waveform_peak_scaled: float = 0.0
    audio_vu_level: float = 0.0

    # State
    sweet_spot_state: int = 0  # -1=silent, 0=normal, 1=loud
    silence: bool = False
    noise_complete: bool = True


def generate_audio_signal(scenario: str, frame: int, total_frames: int) -> Tuple[float, float]:
    """
    Generate simulated audio signal (max_waveform_val_raw and rms)

    Returns: (max_waveform_val_raw, rms_raw)
    """
    t = frame / total_frames  # 0.0 to 1.0

    if scenario == "constant_music":
        # Steady music at moderate level
        base = 500 + 200 * math.sin(2 * math.pi * t * 10)  # Slow variation
        noise = np.random.normal(0, 50)
        raw = max(10, base + noise)
        rms = raw * 0.7

    elif scenario == "silence_to_loud":
        # Start silent, gradually get loud
        if t < 0.3:
            raw = 20 + np.random.normal(0, 5)  # Quiet noise floor
        elif t < 0.5:
            # Ramp up
            ramp = (t - 0.3) / 0.2
            raw = 20 + ramp * 2000 + np.random.normal(0, 50)
        else:
            raw = 2000 + 500 * math.sin(2 * math.pi * t * 5) + np.random.normal(0, 100)
        rms = max(1, raw * 0.7)

    elif scenario == "loud_to_silence":
        # Start loud, go to silence
        if t < 0.3:
            raw = 2000 + 500 * math.sin(2 * math.pi * t * 5) + np.random.normal(0, 100)
        elif t < 0.5:
            ramp = 1 - (t - 0.3) / 0.2
            raw = 20 + ramp * 2000 + np.random.normal(0, 50)
        else:
            raw = 20 + np.random.normal(0, 5)
        rms = max(1, raw * 0.7)

    elif scenario == "intermittent":
        # Music with gaps (silence periods)
        cycle = (frame % 300) / 300  # 2.5 second cycle
        if cycle < 0.6:
            raw = 800 + 300 * math.sin(2 * math.pi * cycle * 10) + np.random.normal(0, 50)
        else:
            raw = 15 + np.random.normal(0, 3)
        rms = max(1, raw * 0.7)

    elif scenario == "very_quiet":
        # Very low level signal (your actual case!)
        raw = 150 + 100 * math.sin(2 * math.pi * t * 3) + np.random.normal(0, 20)
        raw = max(10, raw)
        rms = raw * 0.7

    elif scenario == "extreme_dynamic":
        # Whisper to scream transitions
        if t < 0.25:
            raw = 30 + np.random.normal(0, 5)
        elif t < 0.35:
            raw = 30 + (t - 0.25) / 0.1 * 5000
        elif t < 0.5:
            raw = 5000 + np.random.normal(0, 500)
        elif t < 0.6:
            raw = 5000 - (t - 0.5) / 0.1 * 4970
        else:
            raw = 30 + np.random.normal(0, 5)
        rms = max(1, raw * 0.7)

    elif scenario == "bad_calibration":
        # Simulate starting with bad calibration (floor > signal)
        # Signal is ~200, but we'll set initial floor to 750 (like your real case)
        raw = 200 + 100 * math.sin(2 * math.pi * t * 5) + np.random.normal(0, 30)
        raw = max(10, raw)
        rms = raw * 0.7

    elif scenario == "spike_during_silence":
        # Mostly silent with occasional loud spikes (door slam, etc)
        if frame % 500 < 10:  # Brief spike every ~4 seconds
            raw = 3000 + np.random.normal(0, 200)
        else:
            raw = 25 + np.random.normal(0, 5)
        rms = max(1, raw * 0.7)

    else:  # default
        raw = 500 + np.random.normal(0, 50)
        rms = raw * 0.7

    return max(1, raw), max(1, rms)


def simulate_frame(state: AudioState, max_waveform_val_raw: float, rms_raw: float) -> AudioState:
    """
    Simulate one frame of the audio pipeline with all AGC systems
    """
    s = AudioState(**vars(state))  # Copy state
    s.max_waveform_val_raw = max_waveform_val_raw

    # =========================================
    # SYSTEM 1: Adaptive Waveform Floor/Ceiling (NEW)
    # From i2s_audio.h:146-206
    # =========================================

    if max_waveform_val_raw < s.adaptive_waveform_floor * 0.9:
        # Signal below floor - floor was too high, quickly adapt down
        s.adaptive_waveform_floor = s.adaptive_waveform_floor * 0.9 + max_waveform_val_raw * 0.8 * 0.1
    elif max_waveform_val_raw < s.adaptive_waveform_floor * 1.2:
        # Signal near floor - slowly raise (silence detection)
        s.adaptive_waveform_floor = s.adaptive_waveform_floor * 0.998 + max_waveform_val_raw * 0.002
    # Above floor = audio playing, don't adjust

    # Adapt ceiling (faster decay to handle spikes gracefully)
    if max_waveform_val_raw > s.adaptive_waveform_ceiling:
        s.adaptive_waveform_ceiling = max_waveform_val_raw
    else:
        # 0.995 = ~26% decay/sec at 60fps (was 0.9995 = 3%/sec)
        s.adaptive_waveform_ceiling = s.adaptive_waveform_ceiling * 0.995 + max_waveform_val_raw * 0.005

    # Sanity bounds
    s.adaptive_waveform_floor = max(5.0, min(10000.0, s.adaptive_waveform_floor))
    if s.adaptive_waveform_ceiling < s.adaptive_waveform_floor * 1.5:
        s.adaptive_waveform_ceiling = s.adaptive_waveform_floor * 1.5

    # Calculate waveform value relative to adaptive floor
    s.max_waveform_val = max(0, max_waveform_val_raw - s.adaptive_waveform_floor)

    # =========================================
    # SYSTEM 2: Max Waveform Follower (EXISTING)
    # From i2s_audio.h:190-201
    # =========================================

    if s.max_waveform_val > s.max_waveform_val_follower:
        delta = s.max_waveform_val - s.max_waveform_val_follower
        s.max_waveform_val_follower += delta * 0.4
    elif s.max_waveform_val < s.max_waveform_val_follower:
        delta = s.max_waveform_val_follower - s.max_waveform_val
        s.max_waveform_val_follower -= delta * 0.02
        s.max_waveform_val_follower = max(1.0, s.max_waveform_val_follower)

    # Normalize peak to 0-1 range
    waveform_range = max(100.0, s.adaptive_waveform_ceiling - s.adaptive_waveform_floor)
    waveform_peak_scaled_raw = s.max_waveform_val / waveform_range

    # Smooth the peak
    if waveform_peak_scaled_raw > s.waveform_peak_scaled:
        delta = waveform_peak_scaled_raw - s.waveform_peak_scaled
        s.waveform_peak_scaled += delta * 0.5
    else:
        delta = s.waveform_peak_scaled - waveform_peak_scaled_raw
        s.waveform_peak_scaled -= delta * 0.5

    s.waveform_peak_scaled = max(0, min(1.0, s.waveform_peak_scaled))

    # =========================================
    # SYSTEM 3: Adaptive VU Floor/Ceiling (NEW)
    # From i2s_audio.h:383-426
    # =========================================

    if rms_raw < s.adaptive_vu_floor * 0.8:
        # Signal well below floor - quickly adapt down
        s.adaptive_vu_floor = s.adaptive_vu_floor * 0.95 + rms_raw * 1.1 * 0.05
    elif rms_raw < s.adaptive_vu_floor * 1.1:
        # Signal near floor - slowly raise
        s.adaptive_vu_floor = s.adaptive_vu_floor * 0.999 + rms_raw * 0.001

    # Track ceiling (faster decay to handle spikes gracefully)
    if rms_raw > s.adaptive_vu_ceiling:
        s.adaptive_vu_ceiling = rms_raw
    else:
        # 0.998 = ~11% decay/sec at 60fps (was 0.9999 = 0.6%/sec)
        s.adaptive_vu_ceiling = s.adaptive_vu_ceiling * 0.998 + rms_raw * 0.002

    # Sanity bounds
    s.adaptive_vu_floor = max(1.0, min(5000.0, s.adaptive_vu_floor))
    if s.adaptive_vu_ceiling < s.adaptive_vu_floor * 2.0:
        s.adaptive_vu_ceiling = s.adaptive_vu_floor * 2.0
    s.adaptive_vu_ceiling = min(32767.0, s.adaptive_vu_ceiling)

    # Calculate VU
    vu_range = max(100.0, s.adaptive_vu_ceiling - s.adaptive_vu_floor)
    s.audio_vu_level = max(0, min(1.0, (rms_raw - s.adaptive_vu_floor) / vu_range))

    # =========================================
    # SYSTEM 4: Min Silent Level Tracker (EXISTING)
    # From i2s_audio.h:278-288
    # This tracks minimum raw level during silence for GDFT AGC
    # =========================================

    # Determine silence state based on adaptive floor
    threshold_silence = s.adaptive_waveform_floor * 1.2

    if max_waveform_val_raw <= threshold_silence:
        s.sweet_spot_state = -1
        # Track minimum during silence
        if max_waveform_val_raw < s.min_silent_level_tracker:
            s.min_silent_level_tracker = max_waveform_val_raw
        else:
            s.min_silent_level_tracker += AGC_FLOOR_RECOVERY_RATE
            s.min_silent_level_tracker = min(s.min_silent_level_tracker, AGC_FLOOR_INITIAL_RESET)
    else:
        s.sweet_spot_state = 0

    # =========================================
    # SYSTEM 5: Goertzel Max Value AGC (EXISTING)
    # From GDFT.h:231-273
    # This controls spectrogram normalization
    # =========================================

    # Simulate magnitude (proportional to raw audio)
    simulated_magnitude = max_waveform_val_raw * 0.01  # Rough scaling

    max_value = simulated_magnitude * 0.995

    if max_value > s.goertzel_max_value:
        delta = max_value - s.goertzel_max_value
        s.goertzel_max_value += delta * 0.0050
    elif s.goertzel_max_value > max_value:
        delta = s.goertzel_max_value - max_value
        s.goertzel_max_value -= delta * 0.0025

    # Dynamic AGC floor from min_silent_level_tracker
    dynamic_agc_floor_raw = max(AGC_FLOOR_MIN_CLAMP_RAW, min(AGC_FLOOR_MAX_CLAMP_RAW, s.min_silent_level_tracker))
    dynamic_agc_floor_scaled = dynamic_agc_floor_raw * AGC_FLOOR_SCALING_FACTOR
    dynamic_agc_floor_scaled = max(AGC_FLOOR_MIN_CLAMP_SCALED, min(AGC_FLOOR_MAX_CLAMP_SCALED, dynamic_agc_floor_scaled))

    if s.goertzel_max_value < dynamic_agc_floor_scaled:
        s.goertzel_max_value = dynamic_agc_floor_scaled

    return s


def run_simulation(scenario: str, duration_seconds: float = 30.0,
                   initial_state: AudioState = None) -> Tuple[List[AudioState], List[float], List[float]]:
    """
    Run a full simulation for a given scenario
    """
    total_frames = int(duration_seconds * FPS)

    state = initial_state if initial_state else AudioState()

    # For "bad_calibration" scenario, set initial state to match real problem
    if scenario == "bad_calibration":
        state.adaptive_waveform_floor = 750.0  # Too high!
        state.adaptive_waveform_ceiling = 1000.0
        state.adaptive_vu_floor = 500.0  # Too high!

    history = []
    raw_values = []
    rms_values = []

    for frame in range(total_frames):
        raw, rms = generate_audio_signal(scenario, frame, total_frames)
        raw_values.append(raw)
        rms_values.append(rms)

        state = simulate_frame(state, raw, rms)
        history.append(AudioState(**vars(state)))

    return history, raw_values, rms_values


def analyze_results(scenario: str, history: List[AudioState], raw_values: List[float], rms_values: List[float]):
    """
    Analyze and print simulation results
    """
    print(f"\n{'='*60}")
    print(f"SCENARIO: {scenario}")
    print(f"{'='*60}")

    # Extract key metrics
    waveform_peaks = [s.waveform_peak_scaled for s in history]
    vu_levels = [s.audio_vu_level for s in history]
    waveform_floors = [s.adaptive_waveform_floor for s in history]
    waveform_ceilings = [s.adaptive_waveform_ceiling for s in history]
    vu_floors = [s.adaptive_vu_floor for s in history]
    goertzel_maxes = [s.goertzel_max_value for s in history]

    # Check for problems
    negative_peaks = sum(1 for p in waveform_peaks if p < 0)
    zero_vu = sum(1 for v in vu_levels if v == 0)
    total = len(history)

    print(f"\n[HEALTH CHECK]")
    print(f"  Negative waveform_peak_scaled: {negative_peaks}/{total} frames ({100*negative_peaks/total:.1f}%)")
    print(f"  Zero audio_vu_level: {zero_vu}/{total} frames ({100*zero_vu/total:.1f}%)")

    # First 10 seconds vs last 10 seconds (convergence)
    first_quarter = total // 4
    last_quarter = total - first_quarter

    early_peak_avg = np.mean(waveform_peaks[:first_quarter])
    late_peak_avg = np.mean(waveform_peaks[last_quarter:])
    early_vu_avg = np.mean(vu_levels[:first_quarter])
    late_vu_avg = np.mean(vu_levels[last_quarter:])

    print(f"\n[CONVERGENCE]")
    print(f"  waveform_peak_scaled: {early_peak_avg:.3f} (early) -> {late_peak_avg:.3f} (late)")
    print(f"  audio_vu_level: {early_vu_avg:.3f} (early) -> {late_vu_avg:.3f} (late)")

    # Adaptive floor tracking
    print(f"\n[ADAPTIVE FLOORS]")
    print(f"  Waveform floor: {waveform_floors[0]:.1f} -> {waveform_floors[-1]:.1f}")
    print(f"  Waveform ceiling: {waveform_ceilings[0]:.1f} -> {waveform_ceilings[-1]:.1f}")
    print(f"  VU floor: {vu_floors[0]:.1f} -> {vu_floors[-1]:.1f}")
    print(f"  Goertzel max: {goertzel_maxes[0]:.3f} -> {goertzel_maxes[-1]:.3f}")

    # Signal stats
    print(f"\n[INPUT SIGNAL]")
    print(f"  Raw range: {min(raw_values):.1f} - {max(raw_values):.1f}")
    print(f"  Raw mean: {np.mean(raw_values):.1f}")

    # Output stats
    print(f"\n[OUTPUT RANGE]")
    print(f"  waveform_peak_scaled: {min(waveform_peaks):.3f} - {max(waveform_peaks):.3f}")
    print(f"  audio_vu_level: {min(vu_levels):.3f} - {max(vu_levels):.3f}")

    # Verdict
    print(f"\n[VERDICT]")
    if negative_peaks == 0 and late_peak_avg > 0.1 and late_vu_avg > 0.1:
        print(f"  ✓ PASS - System converges to healthy state")
    elif negative_peaks > 0:
        print(f"  ✗ FAIL - Negative peaks detected (broken normalization)")
    elif late_peak_avg < 0.05:
        print(f"  ⚠ WARN - Very low output levels (may need sensitivity adjustment)")
    else:
        print(f"  ? UNCERTAIN - Review plots for details")

    return {
        'waveform_peaks': waveform_peaks,
        'vu_levels': vu_levels,
        'waveform_floors': waveform_floors,
        'waveform_ceilings': waveform_ceilings,
        'vu_floors': vu_floors,
        'goertzel_maxes': goertzel_maxes,
        'raw_values': raw_values,
    }


def plot_results(scenario: str, results: dict, save_path: str = None):
    """
    Create visualization of simulation results
    """
    fig, axes = plt.subplots(4, 1, figsize=(14, 12), sharex=True)
    fig.suptitle(f'Audio AGC Simulation: {scenario}', fontsize=14, fontweight='bold')

    frames = range(len(results['waveform_peaks']))
    time_seconds = [f / FPS for f in frames]

    # Plot 1: Raw input signal
    ax1 = axes[0]
    ax1.plot(time_seconds, results['raw_values'], 'b-', alpha=0.7, label='Raw signal')
    ax1.plot(time_seconds, results['waveform_floors'], 'r-', linewidth=2, label='Adaptive floor')
    ax1.plot(time_seconds, results['waveform_ceilings'], 'g-', linewidth=2, label='Adaptive ceiling')
    ax1.set_ylabel('Amplitude')
    ax1.set_title('Input Signal vs Adaptive Bounds')
    ax1.legend(loc='upper right')
    ax1.grid(True, alpha=0.3)

    # Plot 2: Waveform peak scaled (the key output!)
    ax2 = axes[1]
    ax2.plot(time_seconds, results['waveform_peaks'], 'b-', linewidth=1.5)
    ax2.axhline(y=0, color='r', linestyle='--', alpha=0.5, label='Zero line')
    ax2.axhline(y=1, color='g', linestyle='--', alpha=0.5, label='Max (1.0)')
    ax2.fill_between(time_seconds, 0, results['waveform_peaks'], alpha=0.3)
    ax2.set_ylabel('Normalized (0-1)')
    ax2.set_title('waveform_peak_scaled Output')
    ax2.set_ylim(-0.1, 1.1)
    ax2.legend(loc='upper right')
    ax2.grid(True, alpha=0.3)

    # Plot 3: VU Level
    ax3 = axes[2]
    ax3.plot(time_seconds, results['vu_levels'], 'purple', linewidth=1.5)
    ax3.fill_between(time_seconds, 0, results['vu_levels'], alpha=0.3, color='purple')
    ax3.set_ylabel('VU Level (0-1)')
    ax3.set_title('audio_vu_level Output')
    ax3.set_ylim(-0.1, 1.1)
    ax3.grid(True, alpha=0.3)

    # Plot 4: Goertzel AGC
    ax4 = axes[3]
    ax4.plot(time_seconds, results['goertzel_maxes'], 'orange', linewidth=1.5)
    ax4.set_ylabel('Goertzel Max')
    ax4.set_xlabel('Time (seconds)')
    ax4.set_title('goertzel_max_value (Spectrogram AGC)')
    ax4.grid(True, alpha=0.3)

    plt.tight_layout()

    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        print(f"\nPlot saved to: {save_path}")
    else:
        plt.show()

    plt.close()


def main():
    """
    Run all simulation scenarios
    """
    scenarios = [
        "constant_music",      # Normal operation
        "silence_to_loud",     # Startup/transition
        "loud_to_silence",     # Music stops
        "intermittent",        # Music with gaps
        "very_quiet",          # Your actual signal levels!
        "extreme_dynamic",     # Whisper to scream
        "bad_calibration",     # Simulates your broken state
        "spike_during_silence", # Door slams, etc
    ]

    print("=" * 70)
    print("K1 LIGHTWAVE AUDIO AGC SIMULATION")
    print("Testing adaptive tracking system across multiple scenarios")
    print("=" * 70)

    all_results = {}

    for scenario in scenarios:
        history, raw_values, rms_values = run_simulation(scenario, duration_seconds=30.0)
        results = analyze_results(scenario, history, raw_values, rms_values)
        all_results[scenario] = results

        # Save plot
        plot_results(scenario, results, f"simulation/plots/{scenario}.png")

    # Summary
    print("\n" + "=" * 70)
    print("SUMMARY")
    print("=" * 70)

    for scenario, results in all_results.items():
        peaks = results['waveform_peaks']
        vu = results['vu_levels']
        negative = sum(1 for p in peaks if p < 0)
        avg_peak = np.mean(peaks[-int(len(peaks)/4):])  # Last quarter
        avg_vu = np.mean(vu[-int(len(vu)/4):])

        status = "✓" if negative == 0 and avg_peak > 0.05 else "✗"
        print(f"  {status} {scenario:25s} | peak={avg_peak:.3f} | vu={avg_vu:.3f} | neg={negative}")


if __name__ == "__main__":
    import os
    os.makedirs("simulation/plots", exist_ok=True)
    main()

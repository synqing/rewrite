#!/usr/bin/env python3
"""
K1 Lightwave Audio Log Analyzer
================================
Analyzes CSV data captured from the 'audio_log' serial command.

Usage:
    1. On device: Run 'audio_log' command, play audio at various levels
    2. Capture output to file: audio_data.csv
    3. Run: python3 analyze_audio_log.py audio_data.csv

The script will generate:
    - Transfer function plots (input vs output)
    - Adaptive tracking visualization
    - Statistical summary
    - Health assessment
"""

import sys
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

def load_csv(filepath):
    """Load and clean CSV data from audio_log output."""
    # Skip comment lines starting with #
    with open(filepath, 'r') as f:
        lines = [line for line in f if not line.startswith('#')]

    # Write cleaned data to temp and load with pandas
    from io import StringIO
    data = StringIO(''.join(lines))

    df = pd.read_csv(data)

    # Convert timestamp to seconds from start
    df['time_sec'] = (df['timestamp_ms'] - df['timestamp_ms'].iloc[0]) / 1000.0

    return df

def plot_time_series(df, output_dir):
    """Plot all metrics over time."""
    fig, axes = plt.subplots(5, 1, figsize=(14, 12), sharex=True)
    fig.suptitle('Audio Metrics Over Time', fontsize=14, fontweight='bold')

    t = df['time_sec']

    # Plot 1: Raw input signal
    ax = axes[0]
    ax.plot(t, df['raw_peak'], 'b-', alpha=0.7, label='raw_peak')
    ax.plot(t, df['wf_floor'], 'r-', linewidth=2, label='wf_floor')
    ax.plot(t, df['wf_ceiling'], 'g-', linewidth=2, label='wf_ceiling')
    ax.set_ylabel('Amplitude')
    ax.set_title('Raw Input Signal vs Adaptive Bounds')
    ax.legend(loc='upper right')
    ax.grid(True, alpha=0.3)

    # Plot 2: Waveform peak scaled (output)
    ax = axes[1]
    ax.fill_between(t, 0, df['peak_scaled'], alpha=0.5, color='blue')
    ax.axhline(y=0, color='r', linestyle='--', alpha=0.5, label='Zero')
    ax.axhline(y=1, color='g', linestyle='--', alpha=0.5, label='Max')
    ax.set_ylabel('Normalized (0-1)')
    ax.set_title('waveform_peak_scaled Output')
    ax.set_ylim(-0.1, 1.1)
    ax.legend(loc='upper right')
    ax.grid(True, alpha=0.3)

    # Plot 3: VU Level
    ax = axes[2]
    ax.fill_between(t, 0, df['vu_level'], alpha=0.5, color='purple')
    ax.set_ylabel('VU Level (0-1)')
    ax.set_title('audio_vu_level Output')
    ax.set_ylim(-0.1, 1.1)
    ax.grid(True, alpha=0.3)

    # Plot 4: RMS with VU adaptive bounds
    ax = axes[3]
    ax.plot(t, df['rms'], 'b-', alpha=0.7, label='RMS')
    ax.plot(t, df['vu_floor'], 'r-', linewidth=2, label='vu_floor')
    ax.plot(t, df['vu_ceiling'], 'g-', linewidth=2, label='vu_ceiling')
    ax.set_ylabel('RMS Amplitude')
    ax.set_title('RMS Signal vs VU Adaptive Bounds')
    ax.legend(loc='upper right')
    ax.grid(True, alpha=0.3)

    # Plot 5: Silence detection
    ax = axes[4]
    ax.fill_between(t, 0, df['silence'], step='post', alpha=0.5, color='orange')
    ax.set_ylabel('Silence (0/1)')
    ax.set_xlabel('Time (seconds)')
    ax.set_title('Silence Detection')
    ax.set_ylim(-0.1, 1.1)
    ax.grid(True, alpha=0.3)

    plt.tight_layout()
    plt.savefig(output_dir / 'time_series.png', dpi=150)
    plt.close()
    print(f"  Saved: {output_dir / 'time_series.png'}")

def plot_transfer_function(df, output_dir):
    """Plot input vs output transfer function."""
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    fig.suptitle('Transfer Functions (Input → Output)', fontsize=14, fontweight='bold')

    # Waveform transfer function
    ax = axes[0]
    ax.scatter(df['raw_peak'], df['peak_scaled'], alpha=0.3, s=5, c='blue')
    ax.set_xlabel('raw_peak (input)')
    ax.set_ylabel('peak_scaled (output)')
    ax.set_title('Waveform Transfer Function')
    ax.axhline(y=0, color='r', linestyle='--', alpha=0.5)
    ax.axhline(y=1, color='g', linestyle='--', alpha=0.5)
    ax.grid(True, alpha=0.3)

    # Add trend line
    z = np.polyfit(df['raw_peak'], df['peak_scaled'], 1)
    p = np.poly1d(z)
    x_line = np.linspace(df['raw_peak'].min(), df['raw_peak'].max(), 100)
    ax.plot(x_line, p(x_line), 'r-', linewidth=2, label=f'Trend: y={z[0]:.4f}x + {z[1]:.2f}')
    ax.legend()

    # VU transfer function
    ax = axes[1]
    ax.scatter(df['rms'], df['vu_level'], alpha=0.3, s=5, c='purple')
    ax.set_xlabel('RMS (input)')
    ax.set_ylabel('vu_level (output)')
    ax.set_title('VU Transfer Function')
    ax.axhline(y=0, color='r', linestyle='--', alpha=0.5)
    ax.axhline(y=1, color='g', linestyle='--', alpha=0.5)
    ax.grid(True, alpha=0.3)

    # Add trend line
    z = np.polyfit(df['rms'], df['vu_level'], 1)
    p = np.poly1d(z)
    x_line = np.linspace(df['rms'].min(), df['rms'].max(), 100)
    ax.plot(x_line, p(x_line), 'r-', linewidth=2, label=f'Trend: y={z[0]:.4f}x + {z[1]:.2f}')
    ax.legend()

    plt.tight_layout()
    plt.savefig(output_dir / 'transfer_function.png', dpi=150)
    plt.close()
    print(f"  Saved: {output_dir / 'transfer_function.png'}")

def plot_histogram(df, output_dir):
    """Plot distribution of output values."""
    fig, axes = plt.subplots(1, 2, figsize=(12, 4))
    fig.suptitle('Output Value Distributions', fontsize=14, fontweight='bold')

    ax = axes[0]
    ax.hist(df['peak_scaled'], bins=50, alpha=0.7, color='blue', edgecolor='black')
    ax.axvline(x=df['peak_scaled'].mean(), color='r', linestyle='--',
               label=f'Mean: {df["peak_scaled"].mean():.3f}')
    ax.set_xlabel('peak_scaled')
    ax.set_ylabel('Count')
    ax.set_title('Waveform Peak Distribution')
    ax.legend()

    ax = axes[1]
    ax.hist(df['vu_level'], bins=50, alpha=0.7, color='purple', edgecolor='black')
    ax.axvline(x=df['vu_level'].mean(), color='r', linestyle='--',
               label=f'Mean: {df["vu_level"].mean():.3f}')
    ax.set_xlabel('vu_level')
    ax.set_ylabel('Count')
    ax.set_title('VU Level Distribution')
    ax.legend()

    plt.tight_layout()
    plt.savefig(output_dir / 'histogram.png', dpi=150)
    plt.close()
    print(f"  Saved: {output_dir / 'histogram.png'}")

def generate_report(df):
    """Generate statistical summary and health assessment."""
    print("\n" + "=" * 70)
    print("AUDIO SYSTEM ANALYSIS REPORT")
    print("=" * 70)

    duration = df['time_sec'].max()
    samples = len(df)
    fps = samples / duration if duration > 0 else 0

    print(f"\n[CAPTURE INFO]")
    print(f"  Duration: {duration:.1f} seconds")
    print(f"  Samples: {samples}")
    print(f"  Sample Rate: {fps:.1f} Hz")

    print(f"\n[INPUT SIGNAL]")
    print(f"  raw_peak:  min={df['raw_peak'].min():.1f}  max={df['raw_peak'].max():.1f}  mean={df['raw_peak'].mean():.1f}")
    print(f"  RMS:       min={df['rms'].min():.1f}  max={df['rms'].max():.1f}  mean={df['rms'].mean():.1f}")

    print(f"\n[OUTPUT METRICS]")
    print(f"  peak_scaled:  min={df['peak_scaled'].min():.3f}  max={df['peak_scaled'].max():.3f}  mean={df['peak_scaled'].mean():.3f}")
    print(f"  vu_level:     min={df['vu_level'].min():.3f}  max={df['vu_level'].max():.3f}  mean={df['vu_level'].mean():.3f}")

    print(f"\n[ADAPTIVE TRACKING]")
    print(f"  Waveform floor:   start={df['wf_floor'].iloc[0]:.1f}  end={df['wf_floor'].iloc[-1]:.1f}")
    print(f"  Waveform ceiling: start={df['wf_ceiling'].iloc[0]:.1f}  end={df['wf_ceiling'].iloc[-1]:.1f}")
    print(f"  VU floor:         start={df['vu_floor'].iloc[0]:.1f}  end={df['vu_floor'].iloc[-1]:.1f}")
    print(f"  VU ceiling:       start={df['vu_ceiling'].iloc[0]:.1f}  end={df['vu_ceiling'].iloc[-1]:.1f}")

    # Health checks
    print(f"\n[HEALTH CHECKS]")

    negative_peaks = (df['peak_scaled'] < 0).sum()
    zero_vu = (df['vu_level'] == 0).sum()
    silence_pct = df['silence'].mean() * 100

    issues = []

    if negative_peaks > 0:
        issues.append(f"CRITICAL: {negative_peaks} negative peak_scaled values ({100*negative_peaks/samples:.1f}%)")
    else:
        print(f"  [OK] No negative peak_scaled values")

    if zero_vu > samples * 0.5:  # More than 50% zeros is bad
        issues.append(f"WARNING: {zero_vu} zero vu_level values ({100*zero_vu/samples:.1f}%)")
    else:
        print(f"  [OK] VU level active: {100*(1-zero_vu/samples):.1f}% of samples")

    if df['peak_scaled'].mean() < 0.1:
        issues.append(f"WARNING: Low average peak_scaled ({df['peak_scaled'].mean():.3f}) - signal may be too quiet")
    elif df['peak_scaled'].mean() > 0.9:
        issues.append(f"WARNING: High average peak_scaled ({df['peak_scaled'].mean():.3f}) - signal may be clipping")
    else:
        print(f"  [OK] Peak scaled in healthy range (mean={df['peak_scaled'].mean():.3f})")

    # Check ceiling tracking
    ceiling_ratio = df['wf_ceiling'].iloc[-1] / max(1, df['raw_peak'].max())
    if ceiling_ratio > 3:
        issues.append(f"WARNING: Ceiling too high ({df['wf_ceiling'].iloc[-1]:.0f}) vs signal max ({df['raw_peak'].max():.0f})")
    else:
        print(f"  [OK] Ceiling tracking properly (ratio={ceiling_ratio:.2f})")

    if issues:
        print(f"\n[ISSUES FOUND]")
        for issue in issues:
            print(f"  ! {issue}")

    # Verdict
    print(f"\n[VERDICT]")
    if negative_peaks > 0:
        print("  FAIL - System has critical issues (negative outputs)")
    elif len(issues) > 0:
        print("  WARN - System functional but has concerns")
    else:
        print("  PASS - System operating normally")

    print("=" * 70)

def main():
    if len(sys.argv) < 2:
        print("Usage: python3 analyze_audio_log.py <csv_file>")
        print("\nTo capture data:")
        print("  1. Connect to device serial")
        print("  2. Run 'audio_log' command")
        print("  3. Play audio at various levels")
        print("  4. Run 'stop' command")
        print("  5. Save output to .csv file")
        sys.exit(1)

    filepath = Path(sys.argv[1])
    if not filepath.exists():
        print(f"Error: File not found: {filepath}")
        sys.exit(1)

    print(f"Loading: {filepath}")
    df = load_csv(filepath)
    print(f"Loaded {len(df)} samples")

    # Create output directory
    output_dir = filepath.parent / f"{filepath.stem}_analysis"
    output_dir.mkdir(exist_ok=True)

    print(f"\nGenerating plots...")
    plot_time_series(df, output_dir)
    plot_transfer_function(df, output_dir)
    plot_histogram(df, output_dir)

    generate_report(df)

    print(f"\nPlots saved to: {output_dir}/")

if __name__ == "__main__":
    main()

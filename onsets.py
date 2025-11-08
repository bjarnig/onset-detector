#!/usr/bin/env python3
"""
Onset Detection Tool

A flexible onset (transient) detection tool for audio files using librosa.
Detects rhythmic events, drum hits, and other transient sounds in audio.
"""
import argparse
import csv
from pathlib import Path

import librosa
import librosa.display
import matplotlib.pyplot as plt
import numpy as np


def detect_onsets(
    path,
    sr=None,
    hop_length=512,
    sensitivity=0.7,
    backtrack=True,
    percussive_enhance=True,
    aggregate="median",
    duration=None,
):
    """Detect onsets (transients) in an audio file.
    
    Parameters
    ----------
    path : str or Path
        Audio file path (supports .mp3, .wav, .flac, etc.)
    sr : int or None
        Target sample rate. None = use native sample rate
    hop_length : int
        STFT hop length in samples (default: 512)
    sensitivity : float in [0, 1]
        Detection sensitivity. Higher values detect more onsets.
        0.5 is a sensible starting point; 0.7-0.85 catches finer hits.
    backtrack : bool
        If True, refine onset timing to nearest prior spectral flux peak
    percussive_enhance : bool
        Apply harmonic-percussive separation and use percussive component
    aggregate : str
        Channel aggregation method: 'median' or 'mean'
    duration : float or None
        Only process first N seconds of audio. None = process entire file
        
    Returns
    -------
    dict
        Dictionary containing:
        - sr: Sample rate
        - y: Audio signal
        - onset_env: Onset strength envelope
        - hop_length: Hop length used
        - onsets_time: Onset times in seconds
        - onsets_frames: Onset frames
        - onsets_samples: Onset sample indices
        - delta: Detection threshold used
    """
    y, sr = librosa.load(path, sr=sr, mono=True, duration=duration)
    y = librosa.util.normalize(y)

    y_proc = librosa.effects.percussive(y) if percussive_enhance else y

    # Onset envelope (spectral flux)
    agg = np.median if aggregate == "median" else np.mean
    onset_env = librosa.onset.onset_strength(
        y=y_proc, sr=sr, hop_length=hop_length, aggregate=agg
    )

    # Map sensitivity -> delta.
    # librosa's peak picker triggers when local peak > local mean + delta.
    # We scale delta with std(onset_env). Higher sensitivity -> smaller delta.
    env_std = float(np.std(onset_env)) + 1e-8
    # Sensitivity 0.0 -> delta ~ 1.5*std (strict); 1.0 -> delta ~ 0.15*std (lenient)
    delta = (1.5 - 1.35 * np.clip(sensitivity, 0.0, 1.0)) * env_std

    onsets_frames = librosa.onset.onset_detect(
        onset_envelope=onset_env,
        sr=sr,
        hop_length=hop_length,
        units="frames",
        backtrack=backtrack,
        delta=delta,
        pre_max=20,
        post_max=20,   # local peak isolation (tunable)
        pre_avg=20,
        post_avg=20,   # local mean window (tunable)
        wait=10        # minimum frames between onsets
    )

    onsets_time = librosa.frames_to_time(onsets_frames, sr=sr, hop_length=hop_length)
    onsets_samples = librosa.time_to_samples(onsets_time, sr=sr)

    return {
        "sr": sr,
        "y": y,
        "onset_env": onset_env,
        "hop_length": hop_length,
        "onsets_time": onsets_time,
        "onsets_frames": onsets_frames,
        "onsets_samples": onsets_samples,
        "delta": delta,
    }

def save_csv(out_path, onsets_time, onsets_samples):
    """Save detected onsets to CSV file.
    
    Parameters
    ----------
    out_path : str or Path
        Output CSV file path
    onsets_time : array-like
        Onset times in seconds
    onsets_samples : array-like
        Onset sample indices
    """
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["index", "time_seconds", "sample_index", "duration_seconds"])
        for i, (t, s) in enumerate(zip(onsets_time, onsets_samples)):
            # Calculate duration (time since previous onset)
            if i == 0:
                duration = t  # First onset: duration from start
            else:
                duration = t - onsets_time[i - 1]
            writer.writerow([i, f"{t:.6f}", int(s), f"{duration:.6f}"])

def quick_stats(onsets_time):
    """Calculate basic statistics from detected onsets.
    
    Parameters
    ----------
    onsets_time : array-like
        Onset times in seconds
        
    Returns
    -------
    dict
        Statistics including count, mean/median inter-onset intervals, and tempo estimate
    """
    if len(onsets_time) < 2:
        return {
            "count": len(onsets_time),
            "mean_ioi": None,
            "median_ioi": None,
            "tempo_est": None
        }
    iois = np.diff(onsets_time)
    mean_ioi = float(np.mean(iois))
    median_ioi = float(np.median(iois))
    tempo_est = 60.0 / median_ioi if median_ioi > 0 else None
    return {
        "count": len(onsets_time),
        "mean_ioi": mean_ioi,
        "median_ioi": median_ioi,
        "tempo_est": tempo_est
    }

def plot_results(y, sr, onset_env, hop_length, onsets_time, title=None):
    """Plot waveform and onset strength envelope with detected onsets.
    
    Parameters
    ----------
    y : np.ndarray
        Audio signal
    sr : int
        Sample rate
    onset_env : np.ndarray
        Onset strength envelope
    hop_length : int
        Hop length in samples
    onsets_time : array-like
        Onset times in seconds
    title : str, optional
        Plot title suffix
    """
    dur = len(y) / sr

    # Waveform with onsets
    fig, ax = plt.subplots(figsize=(12, 3.2))
    times_wav = np.linspace(0, dur, len(y))
    ax.plot(times_wav, y, linewidth=0.5)
    for t in onsets_time:
        ax.axvline(t, color='r', linestyle="--", linewidth=1, alpha=0.7)
    ax.set_xlim(0, dur)
    ax.set_ylim(-1, 1)
    if title:
        ax.set_title(f"Waveform + Onsets — {title}")
    else:
        ax.set_title("Waveform + Onsets")
    ax.set_xlabel("Time (s)")
    ax.set_ylabel("Amplitude")
    plt.tight_layout()

    # Onset envelope with onsets
    fig2, ax2 = plt.subplots(figsize=(12, 3.2))
    times = librosa.frames_to_time(
        np.arange(len(onset_env)), sr=sr, hop_length=hop_length
    )
    ax2.plot(times, onset_env)
    for t in onsets_time:
        ax2.axvline(t, color='r', linestyle="--", linewidth=1, alpha=0.7)
    ax2.set_xlim(0, times[-1] if len(times) else 0)
    ax2.set_title("Onset Strength Envelope + Detected Onsets")
    ax2.set_xlabel("Time (s)")
    ax2.set_ylabel("Strength")
    plt.tight_layout()
    plt.show()

def main():
    """Command-line interface for onset detection."""
    p = argparse.ArgumentParser(
        description="Detect onsets (transients) from an audio file using librosa.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter
    )
    p.add_argument("audio", type=str, help="Path to audio file (.mp3, .wav, .flac, etc.)")
    p.add_argument("--sr", type=int, default=None, help="Sample rate (None = use native)")
    p.add_argument("--hop", type=int, default=512, help="Hop length in samples")
    p.add_argument("--sensitivity", type=float, default=0.7, help="Detection sensitivity (0.0-1.0, higher = more onsets)")
    p.add_argument("--duration", type=float, default=None, help="Process only first N seconds (None = entire file)")
    p.add_argument("--no-backtrack", action="store_true", help="Disable backtracking to transient peak")
    p.add_argument("--no-perc", action="store_true", help="Disable percussive enhancement (HPSS)")
    p.add_argument("--aggregate", choices=["median", "mean"], default="median", help="Channel aggregation method")
    p.add_argument("--csv", type=str, default=None, help="Output CSV file path for detected onsets")
    p.add_argument("--plot", action="store_true", help="Display visualization plots")
    args = p.parse_args()

    result = detect_onsets(
        path=args.audio,
        sr=args.sr,
        hop_length=args.hop,
        sensitivity=args.sensitivity,
        backtrack=not args.no_backtrack,
        percussive_enhance=not args.no_perc,
        aggregate=args.aggregate,
        duration=args.duration,
    )

    stats = quick_stats(result["onsets_time"])

    print(f"Detected {stats['count']} onsets")
    if stats["median_ioi"] is not None:
        print(f"Median IOI: {stats['median_ioi']:.4f} s   ~Tempo: {stats['tempo_est']:.2f} BPM")
        print(f"Mean   IOI: {stats['mean_ioi']:.4f} s")

    if args.csv:
        save_csv(args.csv, result["onsets_time"], result["onsets_samples"])
        print(f"Wrote CSV: {args.csv}")

    if args.plot:
        title = Path(args.audio).name
        plot_results(
            y=result["y"],
            sr=result["sr"],
            onset_env=result["onset_env"],
            hop_length=result["hop_length"],
            onsets_time=result["onsets_time"],
            title=title,
        )

if __name__ == "__main__":
    main()
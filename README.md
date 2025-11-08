# Onset Detector

A flexible and powerful onset (transient) detection tool for audio files, built on [librosa](https://librosa.org/). Detects rhythmic events, drum hits, and other percussive transients in audio with high precision and customizable sensitivity.

## Features

- **Flexible Detection**: Adjustable sensitivity parameter for fine-tuning onset detection
- **Multiple Audio Formats**: Supports .mp3, .wav, .flac, and other common formats
- **Percussive Enhancement**: Optional HPSS (Harmonic-Percussive Source Separation) for improved percussion detection
- **Precise Timing**: Backtracking to spectral flux peaks for accurate onset alignment
- **CSV Export**: Export detected onsets with timing and inter-onset intervals
- **Visualization**: Plot waveforms and onset strength envelopes
- **SuperCollider Integration**: Included scripts for real-time onset playback

## Installation

### Prerequisites

- Python 3.7 or higher
- FFmpeg (for MP3 support)

### macOS

```bash
# Install FFmpeg
brew install ffmpeg

# Install Python dependencies
pip install librosa soundfile numpy matplotlib
```

### Linux

```bash
# Install FFmpeg
sudo apt-get install ffmpeg

# Install Python dependencies
pip install librosa soundfile numpy matplotlib
```

### Using Requirements File

Alternatively, create a `requirements.txt` file:

```
librosa>=0.10.0
soundfile>=0.12.0
numpy>=1.20.0
matplotlib>=3.5.0
```

Then install:

```bash
pip install -r requirements.txt
```

## Usage

### Basic Usage

Detect onsets in an audio file:

```bash
python onsets.py your_audio.mp3
```

### Export to CSV

Save detected onsets to a CSV file:

```bash
python onsets.py your_audio.mp3 --csv onsets.csv
```

### Visualization

Display waveform and onset strength plots:

```bash
python onsets.py your_audio.mp3 --plot
```

### Adjust Sensitivity

Control detection sensitivity (0.0 = strict, 1.0 = lenient):

```bash
# More onsets
python onsets.py your_audio.mp3 --sensitivity 0.85

# Fewer onsets
python onsets.py your_audio.mp3 --sensitivity 0.5
```

### Process Partial Audio

Process only the first N seconds:

```bash
python onsets.py your_audio.mp3 --duration 30
```

### Advanced Options

```bash
python onsets.py your_audio.mp3 \
  --sensitivity 0.75 \
  --hop 256 \
  --aggregate median \
  --csv output.csv \
  --plot
```

## Command-Line Options

| Option | Default | Description |
|--------|---------|-------------|
| `audio` | Required | Path to audio file |
| `--sr` | Native | Sample rate (Hz) |
| `--hop` | 512 | Hop length in samples |
| `--sensitivity` | 0.7 | Detection sensitivity (0.0-1.0) |
| `--duration` | None | Process only first N seconds |
| `--no-backtrack` | False | Disable onset backtracking |
| `--no-perc` | False | Disable percussive enhancement |
| `--aggregate` | median | Channel aggregation method (median/mean) |
| `--csv` | None | Output CSV file path |
| `--plot` | False | Display visualization plots |

## CSV Output Format

The exported CSV contains the following columns:

- `index`: Sequential onset number (0-based)
- `time_seconds`: Onset time in seconds
- `sample_index`: Onset position in samples
- `duration_seconds`: Time since previous onset (inter-onset interval)

Example:

```csv
index,time_seconds,sample_index,duration_seconds
0,0.139229,6144,0.139229
1,0.464399,20480,0.325170
2,0.789569,34816,0.325170
```

## SuperCollider Integration

Two SuperCollider scripts are included for real-time onset playback:

### 1. Print Onsets (`play_onsets.scd`)

Reads the CSV and prints onset information to the post window:

```supercollider
// Load and execute the script
"play_onsets.scd".loadPaths;

// Control playback
Tdef(\playOnsets).play;
Tdef(\playOnsets).stop;
Tdef(\playOnsets).reset.play;
```

### 2. Sonify Onsets (`play_onsets_sound.scd`)

Triggers audio clicks at detected onset times:

```supercollider
// Boot the server first
s.boot;

// Load and execute the script (auto-plays)
"play_onsets_sound.scd".loadPaths;

// Control playback
Tdef(\playOnsets).play;
Tdef(\playOnsets).stop;
```

**Note**: Update the CSV path in the `.scd` files to match your output location.

## How It Works

The onset detector uses librosa's onset detection algorithm based on spectral flux:

1. **Load Audio**: Audio is loaded and normalized
2. **HPSS (Optional)**: Harmonic-Percussive Source Separation extracts the percussive component
3. **Onset Strength**: Spectral flux is computed to create an onset strength envelope
4. **Peak Picking**: Local peaks in the envelope are identified as onsets
5. **Backtracking (Optional)**: Onset times are refined to the nearest prior spectral flux peak
6. **Export**: Results can be saved to CSV or visualized

The sensitivity parameter controls the detection threshold:
- Higher sensitivity (0.7-0.9) detects more subtle onsets
- Lower sensitivity (0.3-0.6) detects only prominent transients

## Examples

### Electronic Music with Strong Beats

```bash
python onsets.py techno_track.mp3 --sensitivity 0.6 --csv onsets.csv
```

### Acoustic Drums with Fast Rolls

```bash
python onsets.py drum_solo.mp3 --sensitivity 0.85 --hop 256 --csv onsets.csv
```

### Live Recording Analysis

```bash
python onsets.py concert.mp3 --no-perc --sensitivity 0.7 --plot
```

## Troubleshooting

### No onsets detected

- Try increasing `--sensitivity` (e.g., 0.85)
- Try decreasing `--hop` for better time resolution (e.g., 256)
- Use `--plot` to inspect the onset strength envelope

### Too many false positives

- Decrease `--sensitivity` (e.g., 0.5)
- Enable `--no-perc` if percussive enhancement is creating artifacts
- Increase `--hop` for more smoothing

### Import errors

Make sure all dependencies are installed:

```bash
pip install --upgrade librosa soundfile numpy matplotlib
```

## License

MIT License

## Contributing

Contributions are welcome! Please feel free to submit issues or pull requests.

## Acknowledgments

Built with [librosa](https://librosa.org/), a Python package for music and audio analysis.

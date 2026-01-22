# Modern Earnings Visualization

An animated waveform visualization with network graph background for earnings call transcripts.

## Requirements

- Python 3.14+
- [uv](https://docs.astral.sh/uv/) (Python package manager)
- ffmpeg (required for video rendering)

## Setup

1. **Install ffmpeg** (if not already installed):

   ```bash
   # macOS
   brew install ffmpeg

   # Linux (Debian/Ubuntu)
   sudo apt install ffmpeg

   # Linux (RHEL/Fedora)
   sudo dnf install ffmpeg

   # Windows - download from https://ffmpeg.org
   ```

2. **Install uv** (if not already installed):

   ```bash
   curl -LsSf https://astral.sh/uv/install.sh | sh
   ```

3. **Install dependencies**:

   ```bash
   uv sync
   ```

## Usage

Run the visualization generator:

```bash
uv run python main.py
```

This will render a 12-second seamless looping video to `modern_earnings_viz.mp4`.

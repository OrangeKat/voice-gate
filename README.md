# Voice Gate

Voice-activated mic gate that only unmutes for **your** voice. Uses speaker verification to block external voices, background noise, and other speakers.

## How It Works

1. **Enrollment** — Record voice samples to create a unique voiceprint
2. **Real-time processing** — Captures mic audio in 480ms chunks
3. **VAD** — Silero VAD detects if anyone is speaking
4. **Speaker verification** — Resemblyzer checks if it's _your_ voice
5. **Virtual mic** — Forwards only your audio to a virtual microphone device

Apps (Discord, Zoom, etc.) use the virtual mic instead of your real mic.

## System Dependencies

### Linux

```bash
# Ubuntu/Debian
sudo apt install libportaudio2 portaudio19-dev libsndfile1 pulseaudio-utils

# Arch
sudo pacman -S portaudio libsndfile

# Fedora
sudo dnf install portaudio portaudio-devel libsndfile pulseaudio-utils
```

PipeWire users: install `pipewire-pulse` for `pactl` compatibility.

### Windows

1. Install [Python 3.11+](https://www.python.org/downloads/)
2. Install [uv](https://docs.astral.sh/uv/getting-started/installation/) (or use pip)
3. Download and install **[VB-Audio Virtual Cable](https://vb-audio.com/Cable/)** (free) — this creates the virtual microphone device

## Setup

```bash
uv sync
```

## Usage

### 1. Enroll your voice

```bash
uv run python enroll.py
```

Records 3 samples of 5 seconds each. Speak naturally in a quiet room. Your voiceprint is saved to `~/.voice_gate/voice_profile.npy`.

### 2. Run the gate

```bash
uv run python main.py
```

Then select the virtual mic as your microphone in your apps:

- **Linux**: Select "Voice Gate Virtual Mic"
- **Windows**: Select "CABLE Output (VB-Audio Virtual Cable)"

## Tuning

Edit `voice_gate/config.py`:

| Parameter                 | Default | Description                                    |
| ------------------------- | ------- | ---------------------------------------------- |
| `SPEAKER_THRESHOLD`       | `0.75`  | Cosine similarity threshold. Higher = stricter |
| `VAD_THRESHOLD`           | `0.5`   | VAD sensitivity. Lower = more sensitive        |
| `RECENT_VERIFY_TIMEOUT`   | `30.0`  | Seconds to stay verified after last speech     |
| `SILENCE_TIMEOUT_SAMPLES` | `9600`  | Silence samples (600ms) before resetting       |

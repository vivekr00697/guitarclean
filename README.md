\# GuitarClean 🎸



A personal audio processing tool I built to clean up my own guitar + vocal home recordings.



As a guitarist, I constantly dealt with two problems:

\- \*\*Background noise\*\* — room hum, AC, ambient sounds bleeding into recordings

\- \*\*Fret squeaks \& string creaks\*\* — the mechanical noise from fingers sliding on strings



GuitarClean solves both using spectral noise gating and transient-based suppression.



\---



\## Features



\- \*\*Background noise removal\*\* — profiles a quiet region of your recording and uses spectral gating to suppress it across the full track

\- \*\*Fret squeak suppression\*\* — detects short high-frequency transients (squeaks, string slides) and soft-gates them without affecting the musical signal

\- \*\*Auto noise profiling\*\* — automatically picks the quietest segment (start or end) as the noise reference

\- \*\*Stereo support\*\* — processes each channel independently

\- \*\*Batch processing\*\* — clean an entire folder of recordings in one command

\- \*\*Peak normalisation\*\* — output is always normalised to -1 dBFS



\---



\## Installation



```bash

pip install -r requirements.txt

```



\---



\## Usage



\### Single file

```bash

python main.py input.wav

\# Output: input\_clean.wav



python main.py my\_recording.wav output.wav --noise-reduction 0.9 --fret-suppression 0.7

```



\### Batch processing

```bash

python batch.py ./recordings ./cleaned

```



\### Options



| Flag | Default | Description |

|------|---------|-------------|

| `--noise-reduction` | 0.85 | Background noise suppression strength (0.0 – 1.0) |

| `--fret-suppression` | 0.60 | Fret squeak suppression strength (0.0 – 1.0) |

| `--stationary` | False | Use stationary noise model (best for constant hum/fan noise) |

| `--profile-duration` | 1.0 | Seconds of silence to use as noise profile |



\---



\## How it works



1\. \*\*Noise profiling\*\* — Picks the quietest 1-second window from your recording as the noise reference

2\. \*\*Spectral gating\*\* (via `noisereduce`) — Computes the noise floor in the frequency domain and attenuates frequencies that fall below the signal-to-noise threshold

3\. \*\*Fret suppression\*\* — High-pass filters the signal, computes short-time energy in 10ms frames, and soft-gates frames where high-frequency energy spikes above the mean (characteristic of squeaks, not musical notes)

4\. \*\*Normalisation\*\* — Peak-normalises the output to -1 dBFS



\---



\## Supported formats



`.wav` `.flac` `.mp3` `.ogg` `.aiff`



\---



\## Tech stack



\- `librosa` — audio loading, high-pass filtering, effects

\- `noisereduce` — spectral gating and noise reduction

\- `soundfile` — audio file I/O

\- `numpy` / `scipy` — signal processing and mask smoothing



\---



\*Built for personal use. Works best when your recording has at least 0.5–1 second of silence at the start or end for noise profiling.\*


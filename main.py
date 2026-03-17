import argparse
import os
import sys
import numpy as np
import soundfile as sf
import librosa
import noisereduce as nr
from pathlib import Path


def load_audio(path: str):
    """Load audio file, return (samples, sample_rate)."""
    print(f"[+] Loading: {path}")
    y, sr = librosa.load(path, sr=None, mono=False)
    # If stereo, keep both channels
    if y.ndim == 1:
        y = y[np.newaxis, :]  # shape (1, N)
    print(f"    Channels : {y.shape[0]}")
    print(f"    Sample rate: {sr} Hz")
    print(f"    Duration : {y.shape[1] / sr:.2f}s")
    return y, sr


def profile_noise(y: np.ndarray, sr: int, profile_duration: float = 1.0):
    """
    Auto-detect a quiet region at the start or end of the track
    to use as the noise profile. Falls back to first N seconds.
    """
    n_samples = int(profile_duration * sr)
    # Use the quieter of the first vs last segment
    start_rms = np.sqrt(np.mean(y[:, :n_samples] ** 2))
    end_rms   = np.sqrt(np.mean(y[:, -n_samples:] ** 2))
    if end_rms < start_rms:
        noise_clip = y[:, -n_samples:]
        print(f"[+] Noise profile: last {profile_duration}s (RMS {end_rms:.5f})")
    else:
        noise_clip = y[:, :n_samples]
        print(f"[+] Noise profile: first {profile_duration}s (RMS {start_rms:.5f})")
    return noise_clip


def reduce_noise_channel(y_ch: np.ndarray, noise_ch: np.ndarray, sr: int,
                          prop_decrease: float, stationary: bool):
    """Apply noisereduce to a single channel."""
    return nr.reduce_noise(
        y=y_ch,
        y_noise=noise_ch,
        sr=sr,
        prop_decrease=prop_decrease,
        stationary=stationary,
        n_fft=2048,
        hop_length=512,
        n_std_thresh_stationary=1.5,
    )


def reduce_fret_noise(y: np.ndarray, sr: int, strength: float = 0.6):
    """
    Attenuate fret buzz / string squeaks using transient shaping.
    Squeaks are short-duration, high-frequency transients — we detect
    them via a high-pass filtered energy burst and gate them.
    """
    print("[+] Applying fret/squeak suppression...")
    cleaned = np.zeros_like(y)
    for ch in range(y.shape[0]):
        sig = y[ch]
        # High-pass filter to isolate squeak frequencies (>3 kHz)
        sig_hp = librosa.effects.preemphasis(sig, coef=0.97)
        # Short-time energy of the high-pass signal
        frame_len = int(0.01 * sr)   # 10 ms frames
        hop = frame_len // 2
        energy = np.array([
            np.sum(sig_hp[i:i+frame_len] ** 2)
            for i in range(0, len(sig_hp) - frame_len, hop)
        ])
        # Threshold: mean + k*std of high-freq energy
        threshold = np.mean(energy) + strength * np.std(energy)
        # Build a gain mask
        mask = np.ones(len(sig))
        for i, e in enumerate(energy):
            if e > threshold:
                start = i * hop
                end   = start + frame_len
                # Soft-suppress rather than hard-gate
                mask[start:end] = np.minimum(mask[start:end], 0.25)
        # Smooth the mask to avoid clicks
        from scipy.ndimage import uniform_filter1d
        mask = uniform_filter1d(mask, size=int(0.02 * sr))
        cleaned[ch] = sig * mask
    return cleaned


def normalise(y: np.ndarray, target_db: float = -1.0):
    """Peak-normalise to target_db."""
    peak = np.max(np.abs(y))
    if peak == 0:
        return y
    target_linear = 10 ** (target_db / 20)
    return y * (target_linear / peak)


def process(input_path: str, output_path: str,
            noise_reduction: float = 0.85,
            fret_suppression: float = 0.6,
            stationary: bool = False,
            profile_duration: float = 1.0):

    y, sr = load_audio(input_path)
    noise_clip = profile_noise(y, sr, profile_duration)

    print(f"[+] Running background noise reduction (strength={noise_reduction})...")
    cleaned = np.zeros_like(y)
    for ch in range(y.shape[0]):
        cleaned[ch] = reduce_noise_channel(
            y[ch], noise_clip[ch], sr,
            prop_decrease=noise_reduction,
            stationary=stationary
        )

    if fret_suppression > 0:
        cleaned = reduce_fret_noise(cleaned, sr, strength=fret_suppression)

    cleaned = normalise(cleaned)

    # Write output
    out = cleaned.T if cleaned.shape[0] > 1 else cleaned[0]
    sf.write(output_path, out, sr)
    print(f"[+] Saved clean audio → {output_path}")


def main():
    parser = argparse.ArgumentParser(
        description="GuitarClean — Remove background noise and fret squeaks from guitar/vocal recordings"
    )
    parser.add_argument("input",  help="Input audio file (.wav, .flac, .mp3, .ogg)")
    parser.add_argument("output", nargs="?", help="Output file (default: <input>_clean.wav)")
    parser.add_argument("--noise-reduction", type=float, default=0.85,
                        help="Background noise reduction strength 0.0–1.0 (default: 0.85)")
    parser.add_argument("--fret-suppression", type=float, default=0.6,
                        help="Fret/squeak suppression strength 0.0–1.0 (default: 0.6)")
    parser.add_argument("--stationary", action="store_true",
                        help="Treat noise as stationary (e.g. constant hum/fan)")
    parser.add_argument("--profile-duration", type=float, default=1.0,
                        help="Seconds of silence to use as noise profile (default: 1.0)")

    args = parser.parse_args()

    if not os.path.exists(args.input):
        print(f"[!] File not found: {args.input}")
        sys.exit(1)

    if args.output is None:
        stem = Path(args.input).stem
        args.output = str(Path(args.input).parent / f"{stem}_clean.wav")

    process(
        input_path=args.input,
        output_path=args.output,
        noise_reduction=args.noise_reduction,
        fret_suppression=args.fret_suppression,
        stationary=args.stationary,
        profile_duration=args.profile_duration,
    )


if __name__ == "__main__":
    main()
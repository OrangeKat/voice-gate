import sys
import time
import numpy as np
import sounddevice as sd
from voice_gate.config import (
    SAMPLE_RATE,
    CHANNELS,
    DTYPE,
    ENROLLMENT_DURATION,
    ENROLLMENT_COUNT,
    EMBEDDING_FILE,
)
from voice_gate.speaker import create_embedding, save_profile, SpeakerVerifier


PROMPTS = [
    "Read aloud: 'The quick brown fox jumps over the lazy dog near the river bank.'",
    "Say anything naturally, like describing what you had for lunch.",
    "Count from one to twenty at a comfortable pace.",
]


def record_sample(duration: int) -> np.ndarray:
    print(f"  Recording for {duration} seconds... ", end="", flush=True)
    audio = sd.rec(
        int(duration * SAMPLE_RATE),
        samplerate=SAMPLE_RATE,
        channels=CHANNELS,
        dtype=DTYPE,
    )
    for i in range(duration):
        time.sleep(1)
        print("█", end="", flush=True)
    sd.wait()
    print(" Done!")
    return audio.flatten()


def test_profile():
    print("\nTesting your profile... Speak for 3 seconds:")
    input("  Press Enter when ready...")
    audio = record_sample(3)

    verifier = SpeakerVerifier()
    is_user, score = verifier.verify(audio)

    if is_user:
        print(f"  \033[92m✓ Verified!\033[0m (similarity: {score:.2f})")
    else:
        print(f"  \033[91m✗ Not verified\033[0m (similarity: {score:.2f})")
        print("  Try re-enrolling in a quieter environment or adjusting SPEAKER_THRESHOLD.")


def main():
    print("=== Voice Gate - Speaker Enrollment ===")
    print("This creates a voice profile unique to you.")
    print("Speak naturally in a quiet environment.\n")

    recordings = []
    for i in range(ENROLLMENT_COUNT):
        prompt = PROMPTS[i] if i < len(PROMPTS) else "Say anything naturally."
        print(f"Sample {i + 1}/{ENROLLMENT_COUNT}: {prompt}")
        input("  Press Enter when ready...")
        audio = record_sample(ENROLLMENT_DURATION)
        recordings.append(audio)
        print()

    print("Processing samples...")
    embedding = create_embedding(recordings)
    save_profile(embedding)
    print(f"Voice profile saved to: {EMBEDDING_FILE}\n")

    while True:
        answer = input("Test the profile? [Y/n] ").strip().lower()
        if answer in ("", "y", "yes"):
            test_profile()
            break
        elif answer in ("n", "no"):
            break

    print("\nEnrollment complete! Run 'uv run python main.py' to start the voice gate.")


if __name__ == "__main__":
    main()

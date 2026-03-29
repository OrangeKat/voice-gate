import time
import numpy as np
import sounddevice as sd
from voice_gate.config import (
    SAMPLE_RATE,
    CHANNELS,
    DTYPE,
    CHUNK_SAMPLES,
    VERIFY_MIN_SAMPLES,
    REVERIFY_SAMPLES,
    SILENCE_TIMEOUT_SAMPLES,
    RECENT_VERIFY_TIMEOUT,
)
from voice_gate.vad import VoiceActivityDetector
from voice_gate.speaker import SpeakerVerifier
from voice_gate.virtual_mic import VirtualMic


class VoiceGate:
    def __init__(self):
        print("Loading VAD model...")
        self.vad = VoiceActivityDetector()
        print("Loading speaker verification model...")
        self.speaker = SpeakerVerifier()
        self.virtual_mic = VirtualMic()

        self._verified = False
        self._last_verified_at = 0.0
        self._speech_buffer: list[np.ndarray] = []
        self._speech_sample_count = 0
        self._samples_since_verify = 0
        self._silence_samples = 0
        self._running = False

    @property
    def recently_verified(self) -> bool:
        return self._verified and (
            time.time() - self._last_verified_at < RECENT_VERIFY_TIMEOUT
        )

    def _process_chunk(
        self,
        audio: np.ndarray,
        raw_chunk: np.ndarray,
        output_stream: sd.OutputStream,
    ):
        has_speech = self.vad.process_chunk(audio)

        if has_speech:
            self._silence_samples = 0

            if self.recently_verified:
                self._last_verified_at = time.time()
                output_stream.write(raw_chunk)
            else:
                output_stream.write(np.zeros_like(raw_chunk))

            self._speech_buffer.append(audio)
            self._speech_sample_count += len(audio)
            self._samples_since_verify += len(audio)

            do_verify = False
            if self.recently_verified and self._samples_since_verify >= REVERIFY_SAMPLES:
                do_verify = True
            elif not self.recently_verified and self._speech_sample_count >= VERIFY_MIN_SAMPLES:
                do_verify = True

            if do_verify:
                combined = np.concatenate(self._speech_buffer)
                is_user, score = self.speaker.verify(combined[-SAMPLE_RATE * 3 :])
                self._speech_buffer.clear()
                self._speech_sample_count = 0
                self._samples_since_verify = 0

                if is_user:
                    self._verified = True
                    self._last_verified_at = time.time()
                    print(f"\r\033[92m● Gate OPEN\033[0m (score: {score:.2f})", end="", flush=True)
                else:
                    self._verified = False
                    print(f"\r\033[91m○ Gate CLOSED\033[0m (score: {score:.2f})", end="", flush=True)
        else:
            self._silence_samples += len(audio)

            if self._silence_samples >= SILENCE_TIMEOUT_SAMPLES:
                self._speech_buffer.clear()
                self._speech_sample_count = 0
                self._samples_since_verify = 0
                self.vad.reset()

            output_stream.write(np.zeros_like(raw_chunk))

    def run(self):
        with self.virtual_mic:
            output_device = self.virtual_mic.find_output_device()

            input_stream = sd.InputStream(
                samplerate=SAMPLE_RATE,
                channels=CHANNELS,
                dtype=DTYPE,
                blocksize=CHUNK_SAMPLES,
            )
            output_stream = sd.OutputStream(
                samplerate=SAMPLE_RATE,
                channels=CHANNELS,
                dtype=DTYPE,
                device=output_device,
                blocksize=CHUNK_SAMPLES,
            )

            input_stream.start()
            output_stream.start()
            self._running = True

            print("Voice Gate active. Press Ctrl+C to stop.")
            print("Select 'Voice Gate Virtual Mic' as your mic in your apps.")
            print()

            try:
                while self._running:
                    raw_chunk, overflowed = input_stream.read(CHUNK_SAMPLES)
                    audio = raw_chunk[:, 0].copy()
                    self._process_chunk(audio, raw_chunk, output_stream)
            except KeyboardInterrupt:
                print("\nShutting down...")
            finally:
                self._running = False
                input_stream.stop()
                output_stream.stop()
                input_stream.close()
                output_stream.close()

import torch
import numpy as np
from voice_gate.config import SAMPLE_RATE, VAD_FRAME_SAMPLES, VAD_THRESHOLD


class VoiceActivityDetector:
    def __init__(self, threshold: float = VAD_THRESHOLD):
        self.threshold = threshold
        self.model, _ = torch.hub.load("snakers4/silero-vad", "silero_vad")
        self.model.eval()

    def process_chunk(self, audio: np.ndarray) -> bool:
        for i in range(0, len(audio) - VAD_FRAME_SAMPLES + 1, VAD_FRAME_SAMPLES):
            frame = audio[i : i + VAD_FRAME_SAMPLES]
            tensor = torch.from_numpy(frame).float()
            prob = self.model(tensor, SAMPLE_RATE).item()
            if prob > self.threshold:
                return True
        return False

    def reset(self):
        self.model.reset_states()

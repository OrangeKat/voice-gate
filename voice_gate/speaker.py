import numpy as np
from resemblyzer import VoiceEncoder
from voice_gate.config import EMBEDDING_FILE, SPEAKER_THRESHOLD, PROFILE_DIR


class SpeakerVerifier:
    def __init__(self, threshold: float = SPEAKER_THRESHOLD):
        self.encoder = VoiceEncoder()
        self.threshold = threshold
        self.reference = np.load(EMBEDDING_FILE)

    def verify(self, audio: np.ndarray) -> tuple[bool, float]:
        embedding = self.encoder.embed_utterance(audio)
        similarity = float(np.dot(embedding, self.reference))
        return similarity >= self.threshold, similarity


def create_embedding(recordings: list[np.ndarray]) -> np.ndarray:
    encoder = VoiceEncoder()
    embeddings = [encoder.embed_utterance(rec) for rec in recordings]
    avg = np.mean(embeddings, axis=0)
    avg = avg / np.linalg.norm(avg)
    return avg


def save_profile(embedding: np.ndarray):
    PROFILE_DIR.mkdir(parents=True, exist_ok=True)
    np.save(EMBEDDING_FILE, embedding)

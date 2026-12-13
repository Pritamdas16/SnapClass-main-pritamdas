import io
import wave

import numpy as np
import streamlit as st

# librosa / resemblyzer are imported inside the functions, so the app
# still starts even if the voice packages are not installed.


def analyze_audio(audio_bytes):
    """Returns (duration_in_seconds, loudness_0_to_100) of a recorded WAV."""
    try:
        with wave.open(io.BytesIO(audio_bytes), "rb") as wf:
            frames = wf.readframes(wf.getnframes())
            duration = wf.getnframes() / float(wf.getframerate())
        samples = np.frombuffer(frames, dtype=np.int16)
        peak = float(np.abs(samples).max()) / 32768.0 if samples.size else 0.0
        return duration, min(int(peak * 100 * 2), 100)
    except Exception:
        return None, None


def voice_packages_ready():
    """Returns (True, None) when the voice packages work, else (False, reason)."""
    try:
        import librosa  # noqa: F401
        from resemblyzer import VoiceEncoder, preprocess_wav  # noqa: F401
        return True, None
    except Exception as e:
        return False, f"{type(e).__name__}: {e}"


@st.cache_resource
def load_voice_encoder():
    from resemblyzer import VoiceEncoder
    return VoiceEncoder()


def get_voice_embedding(audio_bytes):
    try:
        import librosa
        from resemblyzer import preprocess_wav

        encoder = load_voice_encoder()

        audio, sr = librosa.load(io.BytesIO(audio_bytes), sr=16000)
        wav = preprocess_wav(audio)
        embedding = encoder.embed_utterance(wav)
        return embedding.tolist()
    except Exception as e:
        st.error(f'Voice recog error: {e}')
        return None


def identify_speaker(new_embedding, candidates_dict, threshold=0.65):
    if new_embedding is None or not candidates_dict:
        return None, 0.0

    best_sid = None
    best_score = -1.0

    for sid, stored_embedding in candidates_dict.items():
        if stored_embedding:
            # embeddings are normalised, so dot product = cosine similarity
            similarity = np.dot(new_embedding, stored_embedding)
            if similarity > best_score:
                best_score = similarity
                best_sid = sid

    if best_score >= threshold:
        return best_sid, best_score

    return None, best_score


def process_bulk_audio(audio_bytes, candidates_dict, threshold=0.65):
    try:
        import librosa
        from resemblyzer import preprocess_wav

        encoder = load_voice_encoder()

        audio, sr = librosa.load(io.BytesIO(audio_bytes), sr=16000)
        segments = librosa.effects.split(audio, top_db=30)

        identified_results = {}

        for start, end in segments:
            # skip very short segments (less than 0.5 second)
            if (end - start) < sr * 0.5:
                continue

            segment_audio = audio[start:end]
            wav = preprocess_wav(segment_audio)
            embedding = encoder.embed_utterance(wav)

            sid, score = identify_speaker(embedding, candidates_dict, threshold)

            if sid:
                if sid not in identified_results or score > identified_results[sid]:
                    identified_results[sid] = score

        return identified_results
    except Exception as e:
        st.error('Bulk process error')
        return {}
"""Run:  python check_voice.py   -> tells exactly why voice does not work."""
import traceback


def step(name, fn):
    try:
        fn()
        print(f"[OK]   {name}")
        return True
    except Exception:
        print(f"[FAIL] {name}")
        traceback.print_exc()
        return False


state = {}

step("import numpy", lambda: __import__("numpy"))
step("import torch", lambda: __import__("torch"))
step("import librosa", lambda: __import__("librosa"))
step("import webrtcvad", lambda: __import__("webrtcvad"))


def load_resemblyzer():
    from resemblyzer import VoiceEncoder, preprocess_wav  # noqa: F401
    state["VoiceEncoder"] = VoiceEncoder


if step("import resemblyzer", load_resemblyzer):
    def build():
        state["encoder"] = state["VoiceEncoder"]("cpu")

    if step("load voice model", build):
        def embed():
            import numpy as np
            wav = (np.random.randn(16000 * 3) * 0.1).astype("float32")
            emb = state["encoder"].embed_utterance(wav)
            print("       embedding size:", len(emb))

        step("create a voice embedding", embed)

print("\nIf every line says [OK], voice enrollment will work.")
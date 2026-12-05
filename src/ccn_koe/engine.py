"""Speech engine: Kokoro-82M (Apache 2.0) through ONNX Runtime, on CPU.

Runs the same on a Mac (Apple silicon) and on a Linux server.
"""
from __future__ import annotations

import hashlib
import io
import os
import urllib.request
from pathlib import Path

import numpy as np
import soundfile as sf

from . import accent
from .voices import Voice

RELEASE = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"
FILES = {
    "kokoro-v1.0.onnx": "7d5df8ecf7d4b1878015a32686053fd0eebe2bc377234608764cc0ef3636a6c5",
    "voices-v1.0.bin": "bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d",
}
MAX_CHARS = 2000


def model_dir() -> Path:
    return Path(os.environ.get("CCN_KOE_HOME", Path.home() / ".ccn-koe")) / "models"


def _sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def fetch(say=print) -> Path:
    """Download the model files once, and check their checksums."""
    d = model_dir()
    d.mkdir(parents=True, exist_ok=True)
    for name, digest in FILES.items():
        p = d / name
        if p.exists() and _sha256(p) == digest:
            say(f"{name}: present")
            continue
        say(f"{name}: downloading")
        tmp = p.with_suffix(".part")
        urllib.request.urlretrieve(RELEASE + name, tmp)
        if _sha256(tmp) != digest:
            tmp.unlink()
            raise RuntimeError(f"{name}: checksum mismatch, file removed")
        tmp.replace(p)
        say(f"{name}: ready")
    return d


class Engine:
    def __init__(self) -> None:
        from kokoro_onnx import Kokoro  # heavy import, kept lazy

        d = model_dir()
        missing = [n for n in FILES if not (d / n).exists()]
        if missing:
            raise FileNotFoundError(f"missing {missing} in {d}; run: ccn-koe fetch")
        self._k = Kokoro(str(d / "kokoro-v1.0.onnx"), str(d / "voices-v1.0.bin"))

    def base_voices(self) -> list[str]:
        return sorted(self._k.get_voices())

    def style(self, voice: Voice) -> np.ndarray:
        unknown = [n for n in voice.blend if n not in self._k.get_voices()]
        if unknown:
            raise ValueError(f"voice {voice.name}: unknown base voices {unknown}")
        return sum(w * self._k.get_voice_style(n) for n, w in voice.blend.items())

    def speak(self, text: str, voice: Voice) -> tuple[np.ndarray, int]:
        text = text.strip()
        if not text:
            raise ValueError("empty text")
        if len(text) > MAX_CHARS:
            raise ValueError(f"text longer than {MAX_CHARS} characters")
        f = 2 ** (voice.pitch / 12)  # < 1 lowers the pitch
        if voice.accent:
            ph = accent.apply(self._k.tokenizer.phonemize(text, voice.lang), voice.accent)
            audio, sr = self._k.create(ph, voice=self.style(voice), speed=voice.speed / f,
                                       lang=voice.lang, is_phonemes=True)
        else:
            audio, sr = self._k.create(text, voice=self.style(voice), speed=voice.speed / f,
                                       lang=voice.lang)
        if f != 1:
            # Play back at rate f: pitch and tempo both change by f; the tempo
            # change was compensated above by speaking at speed / f.
            n = int(len(audio) / f)
            audio = np.interp(np.linspace(0, len(audio) - 1, n), np.arange(len(audio)), audio)
        return audio.astype(np.float32), sr

    def wav_bytes(self, text: str, voice: Voice) -> bytes:
        audio, sr = self.speak(text, voice)
        buf = io.BytesIO()
        sf.write(buf, audio, sr, format="WAV", subtype="PCM_16")
        return buf.getvalue()

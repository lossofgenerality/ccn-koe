"""Voice recipes: a voice is a named, weighted blend of base voices."""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from importlib import resources
from pathlib import Path

try:
    import tomllib
except ModuleNotFoundError:  # Python 3.10
    import tomli as tomllib  # type: ignore


@dataclass
class Voice:
    name: str
    blend: dict[str, float]
    lang: str = "en-gb"
    speed: float = 1.0
    pitch: float = 0.0  # semitones; negative is deeper
    accent: int = 0  # Japanese accent in the sounds, 0-2 (accent.py)
    title: str = ""
    source: str = ""
    extra: dict = field(default_factory=dict)

    def validate(self) -> None:
        if not self.blend:
            raise ValueError(f"voice {self.name}: empty blend")
        if any(w < 0 for w in self.blend.values()):
            raise ValueError(f"voice {self.name}: negative weight")
        total = sum(self.blend.values())
        if abs(total - 1.0) > 1e-6:
            raise ValueError(f"voice {self.name}: weights sum to {total}, not 1")
        if not 0.5 <= self.speed <= 2.0:
            raise ValueError(f"voice {self.name}: speed {self.speed} out of 0.5-2.0")
        if not 0 <= self.accent <= 2:
            raise ValueError(f"voice {self.name}: accent {self.accent} out of 0-2")
        if not -6 <= self.pitch <= 6:
            raise ValueError(f"voice {self.name}: pitch {self.pitch} out of -6 to 6 semitones")


def parse(data: dict, source: str = "") -> Voice:
    known = {"name", "blend", "lang", "speed", "pitch", "accent", "title"}
    v = Voice(
        name=data["name"],
        blend={k: float(w) for k, w in data["blend"].items()},
        lang=data.get("lang", "en-gb"),
        speed=float(data.get("speed", 1.0)),
        pitch=float(data.get("pitch", 0.0)),
        accent=int(data.get("accent", 0)),
        title=data.get("title", ""),
        source=source,
        extra={k: data[k] for k in data if k not in known},
    )
    v.validate()
    return v


def user_dir() -> Path:
    return Path(os.environ.get("CCN_KOE_HOME", Path.home() / ".ccn-koe")) / "voices"


def load_all() -> dict[str, Voice]:
    """Built-in voices first; files in ~/.ccn-koe/voices override them by name."""
    voices: dict[str, Voice] = {}
    for f in resources.files("ccn_koe").joinpath("voices").iterdir():
        if f.name.endswith(".toml"):
            v = parse(tomllib.loads(f.read_text("utf-8")), f"built-in:{f.name}")
            voices[v.name] = v
    d = user_dir()
    if d.is_dir():
        for f in sorted(d.glob("*.toml")):
            v = parse(tomllib.loads(f.read_text("utf-8")), str(f))
            voices[v.name] = v
    return voices

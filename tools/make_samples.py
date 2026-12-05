"""Write one WAV per candidate blend, to compare accents by ear.

Usage: python tools/make_samples.py OUT_DIR
"""
import sys
from pathlib import Path

import soundfile as sf

from ccn_koe.engine import Engine
from ccn_koe.voices import parse

TEXT = ("Good evening. I am Hoshino, of the AI System Programming Laboratory. "
        "Shall we look at today's notes together? Please, take your time.")
CANDIDATES = {
    "A-light": {"bf_emma": 0.70, "jf_alpha": 0.30},
    "B-medium": {"bf_emma": 0.50, "jf_alpha": 0.50},
    "C-warm": {"af_heart": 0.55, "jf_alpha": 0.30, "bf_isabella": 0.15},
    "D-soft": {"bf_isabella": 0.60, "jf_nezumi": 0.40},
    "E-thick-reference": {"jf_alpha": 1.0},
}
# Second round (5 December 2026): E's accent, a little older and deeper.
DEEPER = {
    "E1-deeper": ({"jf_alpha": 1.0}, -1.0, 0.92),
    "E2-deeper-older": ({"jf_alpha": 1.0}, -2.0, 0.90),
    "E3-mature": ({"jf_alpha": 0.8, "jf_gongitsune": 0.2}, -1.5, 0.90),
    "E4-lower-timbre": ({"jf_alpha": 0.8, "jm_kumo": 0.2}, -1.0, 0.90),
}

out = Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=True)
eng = Engine()
for name, blend in CANDIDATES.items():
    v = parse({"name": name, "blend": blend, "speed": 0.95, "lang": "en-gb"})
    audio, sr = eng.speak(TEXT, v)
    sf.write(out / f"hoshino-{name}.wav", audio, sr)
    print(name, blend)
for name, (blend, pitch, speed) in DEEPER.items():
    v = parse({"name": name, "blend": blend, "speed": speed, "pitch": pitch, "lang": "en-gb"})
    audio, sr = eng.speak(TEXT, v)
    sf.write(out / f"hoshino-{name}.wav", audio, sr)
    print(name, blend, pitch, speed)

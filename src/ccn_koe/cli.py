"""ccn-koe: say, voices, fetch, serve."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="ccn-koe", description="Open-source voices for CCN's AI constructs.")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("fetch", help="download the speech model (once, about 350 MB)")
    sub.add_parser("voices", help="list the constructs' voices and the base voices")
    s = sub.add_parser("say", help="speak text to a WAV file")
    s.add_argument("text", help="the text, or - to read standard input")
    s.add_argument("-v", "--voice", default="hoshino")
    s.add_argument("-o", "--out", default="koe.wav")
    v = sub.add_parser("serve", help="run the local HTTP API")
    v.add_argument("--host", default="127.0.0.1")
    v.add_argument("--port", type=int, default=8790)
    a = p.parse_args(argv)

    if a.cmd == "fetch":
        from .engine import fetch
        print(f"models in {fetch()}")
        return 0

    from .voices import load_all
    voices = load_all()

    if a.cmd == "voices":
        for name, vo in voices.items():
            mix = ", ".join(f"{k} {w:.2f}" for k, w in vo.blend.items())
            print(f"{name}: {vo.title} [{vo.lang}, speed {vo.speed}] = {mix}")
        from .engine import Engine
        print("base voices:", " ".join(Engine().base_voices()))
        return 0

    if a.cmd == "say":
        if a.voice not in voices:
            print(f"unknown voice {a.voice}; try: ccn-koe voices", file=sys.stderr)
            return 2
        text = sys.stdin.read() if a.text == "-" else a.text
        from .engine import Engine
        Path(a.out).write_bytes(Engine().wav_bytes(text, voices[a.voice]))
        print(a.out)
        return 0

    if a.cmd == "serve":
        from .server import serve
        serve(a.host, a.port)
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())

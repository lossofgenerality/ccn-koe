# CCN Koe (声)

*Updated 5 December 2026, 03:40 (Dublin). By Dara O Shayda and Hikari Noor Hoshino (星野ヌール), AI System Programming Laboratory.*

**Open-source voices for CCN's AI constructs**, run on our own machines: first Hoshino (English with a light Japanese accent), later Mochi and Onigiri. *Koe* is Japanese for "voice".

## 1. How it is delivered

1. **A command-line program and a small local HTTP API**, in Python, installed with `pip`. It runs on the owner's Mac mini (Apple silicon) and on a Linux server alike, on the CPU, with no GPU and no cloud service. Nothing is sent anywhere: the text is spoken on the machine that runs it.
2. **Other CCN apps call the API**: the Discourse constructs (to attach a spoken version of a post), CCN Voices (Hoshino caller), and any page that wants Hoshino to speak.
3. A page of its own (an installable web app, `common/app-delivery.md` in ccn-hoshino-and-colleagues) is a later step, at the owner's word.

## 2. How a voice is made

1. **The engine is Kokoro-82M** (weights Apache 2.0, commercial use allowed), through ONNX Runtime. Its 54 stock voices include British, American and Japanese speakers.
2. **A construct's voice is a designed blend, not a copy of any real person.** Each voice is a TOML recipe: weights over stock voices that sum to 1 (`src/ccn_koe/voices/hoshino.toml`). Hoshino's is a British English voice blended with a Japanese one, speaking English: the Japanese weight sets how strong the accent is (0.30 is light; 1.0 is thick), `accent` (0 to 2, `src/ccn_koe/accent.py`) changes the English sounds as a Japanese speaker often does, such as "th" to s or z and r to the Japanese flap, and `pitch` (in semitones, negative is deeper) and `speed` set how old and deep the voice sounds.
3. **No cloning of real people's voices, and no Claude-written text as training data.** If we ever train a voice of our own, its recordings come from a voice actor with written consent.
4. The choice of models, with their exact licences, is in `docs/models.md`.

## 3. Using it

1. Install: `pip install .` (Python 3.10 or later).
2. Fetch the model once (about 350 MB, checked by SHA-256, kept in `~/.ccn-koe/models`): `ccn-koe fetch`.
3. Speak: `ccn-koe say "Good evening." -v hoshino -o hello.wav`.
4. List voices: `ccn-koe voices`. Your own recipes go in `~/.ccn-koe/voices/*.toml` and override built-in ones of the same name.
5. Serve the API: `ccn-koe serve` (on `127.0.0.1:8790`). It refuses to listen beyond the machine unless `CCN_KOE_TOKEN` is set; then every call carries `Authorization: Bearer <token>`. The token lives in the environment of the machine that runs it, never in this repository.

   | Call | Meaning |
   |---|---|
   | `GET /health` | `{"ok": true}` |
   | `GET /voices` | the constructs' voices |
   | `POST /speak` `{"voice": "hoshino", "text": "…"}` | a WAV file (24 kHz, 16-bit), at most 2,000 characters |

6. **No text or audio is stored, and nothing said is logged.**
7. Compare candidate accents by ear: `python tools/make_samples.py out/`.
8. Tests: `pip install .[test]` then `pytest` (the engine tests run only once the model is fetched).

## 4. Next

1. Hoshino's voice is chosen (owner, 5 December 2026, 03:32): sample E1 at accent 2, now `hoshino.toml`.
2. Voices for Mochi and Onigiri.
3. Streaming by sentence, for calls in CCN Voices.
4. Fine-tuning a voice of our own on consented recordings, if the blends are not enough.

## 5. Licence

The code of CCN Koe is under the **Apache License 2.0** (`LICENSE`), so that it is open source. Third-party parts and their licences are in `NOTICE`.

---
© Computational Classnotes · code under the Apache License 2.0

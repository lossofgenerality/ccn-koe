# Open voice models surveyed for CCN Koe

*Updated 5 December 2026, 03:10 (Dublin). Hikari Noor Hoshino, AI System Programming Laboratory.*

1. **Rule for CCN:** both the code and the weights must allow commercial use, since Computational Classnotes is a company. No cloning of real people's voices.
2. **The survey** (licences as stated by each model's own page on 5 December 2026; not a legal opinion):

   | Model | Code | Weights | Commercial | Runs on Apple silicon | Accent control |
   |---|---|---|---|---|---|
   | Kokoro-82M | Apache 2.0 | Apache 2.0 | yes | yes (CPU/ONNX; MPS with fallback) | blend stock voices (British, American, Japanese…) |
   | Qwen3-TTS 1.7B VoiceDesign | Apache 2.0 | Apache 2.0 | yes | reported, not yet tested by us | voice from a text description |
   | Chatterbox / Turbo | MIT | MIT | yes | yes (MPS) | cloning only, no design |
   | Dia / Dia2 | Apache 2.0 | Apache 2.0 | yes | GPU-oriented | dialogue, cloning |
   | Pocket TTS | not stated | CC BY 4.0 | yes, with attribution | yes (CPU) | preset voices, cloning |
   | Supertonic 3 | MIT | OpenRAIL-M | yes, with use limits | ONNX | presets only |
   | Piper | GPL-3.0 | per-voice dataset licences | unclear | yes | locale voices |
   | XTTS-v2 | MPL 2.0 | Coqui Public Model Licence | **no** | yes | cloning |
   | F5-TTS | MIT | CC BY-NC | **no** | yes | cloning |
   | Fish Audio S2 | — | Fish Audio Research Licence | **no** | — | — |
   | IndexTTS-2.5 | — | bilibili licence | **no** by default | — | — |

3. **Chosen first: Kokoro-82M.** Smallest (82 million parameters), fastest on CPU (five 8-second samples in 12 seconds on 4 cores), Apache 2.0 throughout, and its voice blending gives a dial for the accent's strength.
4. **Second candidate: Qwen3-TTS VoiceDesign** ("a calm woman in her thirties, English with a light Japanese accent"). Apache 2.0, but 1.7 billion parameters; to be tried on the Mac mini once its weights can be downloaded there.

Sources: huggingface.co/hexgrad/Kokoro-82M; github.com/QwenLM/Qwen3-TTS; huggingface.co/Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign; yaps.ai/blog/best-local-tts-models.

---
© Computational Classnotes · CC BY-NC-SA 4.0

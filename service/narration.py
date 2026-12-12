"""Run one batch of narration in the dedicated Qwen3-TTS environment."""

import json
import sys
from pathlib import Path


def main():
    # Keep model dependencies out of the HTTP server's Python environment.
    import soundfile
    from qwen_tts import Qwen3TTSModel

    job = json.load(sys.stdin)
    config = job["config"]
    output = Path(job["output"])
    model = Qwen3TTSModel.from_pretrained(config["model"], device_map="cuda:0")
    voice = model.create_voice_clone_prompt(
        ref_audio=config["reference_audio"],
        ref_text=Path(config["reference_text"]).read_text(encoding="utf-8-sig").strip(),
    )
    for index, text in enumerate(job["segments"], start=1):
        waves, sample_rate = model.generate_voice_clone(
            text=text, language="Chinese", voice_clone_prompt=voice,
        )
        soundfile.write(output / f"{index:02d}.wav", waves[0], sample_rate, subtype="PCM_16")


if __name__ == "__main__":
    main()

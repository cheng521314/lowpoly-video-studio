"""Run one batch of narration in the dedicated Qwen3-TTS environment."""

import json
import sys
from pathlib import Path


def synthesize_segment(model, voice, text, index, total, decode_upsample_rate):
    # Qwen3-TTS 12Hz emits one codec frame per generation step. Limit short
    # lines well below the default 2048 steps if the model fails to emit EOS.
    token_limit = max(128, 8 * len(text))
    for attempt in (1, 2):
        print(f"Segment {index}/{total}, attempt {attempt}, limit {token_limit} codec frames", flush=True)
        sampling = {} if attempt == 1 else {"do_sample": False, "subtalker_dosample": False}
        waves, sample_rate = model.generate_voice_clone(
            text=text, language="Chinese", voice_clone_prompt=voice,
            max_new_tokens=token_limit, **sampling,
        )
        waveform = waves[0]
        if 0 < len(waveform) < (token_limit - 1) * decode_upsample_rate:
            return waveform, sample_rate
        print(f"Segment {index}/{total} produced empty audio or reached the codec frame limit", flush=True)
    raise RuntimeError(f"Segment {index}/{total} did not finish within its codec frame limit")


def main():
    # Keep model dependencies out of the HTTP server's Python environment.
    import soundfile
    from qwen_tts import Qwen3TTSModel

    job = json.load(sys.stdin)
    config = job["config"]
    output = Path(job["output"])
    tokenizer_config = Path(config["model"]) / "speech_tokenizer/config.json"
    decode_upsample_rate = json.loads(tokenizer_config.read_text(encoding="utf-8"))["decode_upsample_rate"]
    model = Qwen3TTSModel.from_pretrained(config["model"], device_map="cuda:0")
    voice = model.create_voice_clone_prompt(
        ref_audio=config["reference_audio"],
        ref_text=Path(config["reference_text"]).read_text(encoding="utf-8-sig").strip(),
    )
    for index, text in enumerate(job["segments"], start=1):
        waveform, sample_rate = synthesize_segment(
            model, voice, text, index, len(job["segments"]), decode_upsample_rate,
        )
        soundfile.write(output / f"{index:02d}.wav", waveform, sample_rate, subtype="PCM_16")
        print(f"Segment {index}/{len(job['segments'])} saved, {len(waveform) / sample_rate:.2f}s", flush=True)


if __name__ == "__main__":
    main()

"""Burn cumulative Chinese captions and an ordered narration track into a video."""
import argparse
from fractions import Fraction
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
from time import perf_counter
import unicodedata


GAP = Fraction(1, 4)
FONT = "Microsoft YaHei"


def executable(name):
    installed = shutil.which(name)
    if installed:
        return installed
    fallback = Path(f"D:/ffmpeg/bin/{name}.exe")
    if fallback.is_file():
        return fallback.as_posix()
    raise FileNotFoundError(f"{name} not found on PATH or in D:/ffmpeg/bin")


def probe(ffprobe, path, selector):
    result = subprocess.check_output(
        [ffprobe, "-v", "error", "-select_streams", selector, "-show_entries",
         "stream=duration,duration_ts,time_base,width,height", "-of", "json", path]
    )
    stream, = json.loads(result)["streams"]
    if "duration_ts" in stream and "time_base" in stream:
        duration = Fraction(stream["duration_ts"]) * Fraction(stream["time_base"])
    else:
        duration = Fraction(stream["duration"])
    if duration <= 0:
        raise ValueError(f"Nonpositive stream duration: {path}")
    return duration, stream


def glyphs(text):
    units = []
    for char in text:
        if (unicodedata.category(char).startswith("P") or char.isspace()) and units:
            units[-1] += char
        else:
            units.append(char)
    return units


def text_width(text):
    return sum(1 if unicodedata.east_asian_width(c) in "FWA" else 0.6 for c in text)


def layout(units, max_em):
    whole = "".join(units)
    if text_width(whole) <= max_em:
        return None, 100
    breaks = [
        i for i in range(1, len(units))
        if unicodedata.category(units[i - 1][-1]).startswith("P")
    ]
    if not breaks:
        breaks = list(range(1, len(units)))

    def widest(i):
        return max(text_width("".join(units[:i])), text_width("".join(units[i:])))

    boundary = min(breaks, key=widest)
    return boundary, min(100, int(100 * max_em / widest(boundary)))


def ass_time(seconds):
    centiseconds = round(seconds * 100)
    minutes, remainder = divmod(centiseconds, 6000)
    hours, minutes = divmod(minutes, 60)
    whole, fraction = divmod(remainder, 100)
    return f"{hours}:{minutes:02}:{whole:02}.{fraction:02}"


def ass_literal(text):
    if any(c in text for c in "\\{}\r\n"):
        raise ValueError("Subtitle text must be one line without ASS override characters")
    return text


def write_subtitles(path, texts, durations, limit, width, height):
    font_size = round(width * 0.055)
    x, y = round(width / 2), round(height * 0.86)
    rows = [
        "[Script Info]", "ScriptType: v4.00+", f"PlayResX: {width}", f"PlayResY: {height}",
        "WrapStyle: 2", "ScaledBorderAndShadow: yes", "", "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
        f"Style: Caption,{FONT},{font_size},&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,3,0,5,0,0,0,1",
        "", "[Events]",
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
    ]
    start = Fraction(0)
    for text, duration in zip(texts, durations, strict=True):
        units = glyphs(ass_literal(text))
        if not units:
            raise ValueError("Every WAV needs nonempty subtitle text")
        step = duration / len(units)
        split, scale = layout(units, (width - 48) / font_size)
        print(f"Subtitle: start={float(start):.3f}s duration={float(duration):.3f}s "
              f"characters={len(units)} step={float(step):.6f}s wrap={split} scale_x={scale}%",
              flush=True)
        for count in range(1, len(units) + 1):
            begin = start + (count - 1) * step
            end = min(start + count * step, limit)
            if begin >= end:
                break
            if ass_time(begin) == ass_time(end):
                continue
            head = "".join(units[:count if split is None else min(count, split)])
            if split is not None:
                tail = "".join(units[split:count])
                head += r"\N" + (tail or r"{\alpha&HFF&}\h")
            tags = rf"{{\pos({x},{y})\fscx{scale}}}"
            rows.append(f"Dialogue: 0,{ass_time(begin)},{ass_time(end)},Caption,,0,0,0,,{tags}{head}")
        start += duration + GAP
    path.write_text("\n".join(rows) + "\n", encoding="utf-8")


def audio_graph(count, limit):
    filters = []
    for index in range(count):
        padding = ",apad=pad_dur=0.25" if index < count - 1 else ""
        filters.append(
            f"[{index + 1}:a:0]aformat=sample_rates=48000:channel_layouts=mono,"
            f"asetpts=PTS-STARTPTS{padding}[line{index}]"
        )
    lines = "".join(f"[line{index}]" for index in range(count))
    filters.append(f"{lines}concat=n={count}:v=0:a=1,apad,atrim=duration={limit:.9f}[narration]")
    return ";".join(filters)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--video", required=True, type=Path)
    parser.add_argument("--wav", required=True, nargs="+", type=Path)
    parser.add_argument("--text", required=True, nargs="+")
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--preview-seconds", type=Fraction)
    args = parser.parse_args()
    if len(args.wav) != len(args.text):
        parser.error("--wav and --text must contain the same number of items")
    if args.preview_seconds is not None and args.preview_seconds <= 0:
        parser.error("--preview-seconds must be positive")
    video = args.video.resolve().as_posix()
    wavs = [path.resolve().as_posix() for path in args.wav]
    output = args.output.resolve()
    if output.as_posix() in [video, *wavs]:
        parser.error("--output must differ from all inputs")

    ffmpeg, ffprobe = executable("ffmpeg"), executable("ffprobe")
    duration, video_stream = probe(ffprobe, video, "v:0")
    limit = min(duration, args.preview_seconds or duration)
    durations = [probe(ffprobe, wav, "a:0")[0] for wav in wavs]
    total = sum(durations) + GAP * (len(wavs) - 1)
    delta = total - limit
    print(f"Video: {float(duration):.3f}s, output: {float(limit):.3f}s, "
          f"narration with gaps: {float(total):.3f}s, "
          f"trim: {max(float(delta), 0):.3f}s, pad: {max(-float(delta), 0):.3f}s",
          flush=True)
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="compose-") as directory:
        write_subtitles(Path(directory) / "caption.ass", args.text, durations, limit,
                        video_stream["width"], video_stream["height"])
        inputs = [arg for wav in wavs for arg in ("-i", wav)]
        command = [
            ffmpeg, "-hide_banner", "-loglevel", "warning", "-y", "-i", video, *inputs,
            "-filter_complex", audio_graph(len(wavs), float(limit)),
            "-map", "0:v:0", "-map", "[narration]", "-vf", "ass=caption.ass",
            "-t", f"{float(limit):.9f}", "-c:v", "libx264", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-movflags", "+faststart", output.as_posix(),
        ]
        start = perf_counter()
        subprocess.run(command, cwd=directory, check=True)
        print(f"FFmpeg encode: {perf_counter() - start:.3f}s -> {output.as_posix()}", flush=True)


if __name__ == "__main__":
    main()

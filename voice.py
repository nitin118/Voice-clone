import os
import subprocess
import sys
from functools import cache
from pathlib import Path
from uuid import uuid4

import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parent / ".private"
ROOT.mkdir(mode=0o700, exist_ok=True)
os.environ.update(XDG_CACHE_HOME=str(ROOT / "cache"), HF_HOME=str(ROOT / "hf"),
                  GRADIO_ANALYTICS_ENABLED="False", GRADIO_TEMP_DIR=str(ROOT / "ui"),
                  HF_HUB_DISABLE_XET="1", OMP_NUM_THREADS="4")
MEDIA = ROOT / "ui"
MEDIA.mkdir(exist_ok=True)
STYLES = {
    "Natural": "",
    "Teaching": "warm conversational teaching voice, clear emphasis and gentle pauses",
    "Sad": "quiet, genuinely sad, soft and slow with natural pauses",
    "Happy": "bright, cheerful, slightly faster",
    "Serious": "calm, firm, measured delivery",
    "Storytelling": "expressive storytelling with varied rhythm and thoughtful pauses",
}


def decode(path, *options):
    return subprocess.check_output(["ffmpeg", "-nostdin", "-v", "error", "-protocol_whitelist",
                                    "file,pipe", "-i", str(path), "-vn", "-ac", "1", *options])


def candidates(path):
    # Score eight-second windows at one-second intervals, using 50 ms frames.
    samples = np.frombuffer(decode(path, "-ar", "8000", "-f", "s16le", "-"), "<i2")
    frames = samples[:samples.size // 400 * 400].reshape(-1, 400)
    levels = np.sqrt(np.mean((frames.astype("f") / 32768) ** 2, axis=1))
    scores = []
    for i in range(0, len(levels) - 159, 20):
        window = levels[i:i+160]
        low, high = np.percentile(window, [10, 95])
        if high < .002:
            continue
        active = np.mean(window > high * .08)
        score = active - low / high - np.mean(window > .7) - (window[0]+window[-1])/high
        scores.append((score, i // 20))
    chosen = []
    for _, second in sorted(scores, reverse=True):
        if all(abs(second - previous) >= 8 for previous in chosen):
            chosen.append(second)
            if len(chosen) == 5:
                break
    if not chosen:
        raise ValueError("Choose at least eight seconds of audible speech.")
    return chosen


def extract(path, start, seconds):
    if start < 0 or not 3 <= seconds <= 20:
        raise ValueError("Select a 3–20 second clip with a nonnegative start.")
    out = MEDIA / f"{uuid4().hex}.wav"
    decode(path, "-ss", str(start), "-t", str(seconds), "-ar", "44100", str(out))
    audio, rate = sf.read(out)
    if len(audio) < 3 * rate or np.max(abs(audio)) < .001:
        out.unlink()
        raise ValueError("Select at least three seconds of audible speech.")
    return str(out)


@cache
def engine(local=True):
    from voxcpm import VoxCPM
    return VoxCPM.from_pretrained("openbmb/VoxCPM2", device="cpu", optimize=False,
                                  load_denoiser=False, local_files_only=local)


def render(reference, confirmed, text, style, transcript):
    if not reference or not confirmed or not text.strip():
        raise ValueError("Review your reference, confirm the speaker and enter text.")
    options = dict(reference_wav_path=reference, text=text.strip())
    if transcript.strip():
        if style != "Natural":
            raise ValueError("Use Natural for transcript matching or clear the transcript for style control.")
        options.update(prompt_wav_path=reference, prompt_text=transcript.strip())
    elif STYLES[style]:
        options["text"] = f"({STYLES[style]}){text.strip()}"
    model = engine()
    audio = model.generate(**options)
    if not np.isfinite(audio).all() or not np.any(audio):
        raise RuntimeError("Invalid generated audio")
    out = MEDIA / f"speech-{uuid4().hex}.wav"
    sf.write(out, audio, model.tts_model.sample_rate)
    return str(out)


def studio():
    import gradio as gr
    with gr.Blocks(title="Voice Studio") as app:
        gr.Markdown("# Voice Studio\nUpload your class recording. Listen for a clean phrase with only your voice.")
        source = gr.File(file_types=[".mp3", ".wav"], label="Class recording")
        scan = gr.Button("Suggest start times")
        times = gr.Radio(label="Candidate starts in seconds · energy estimates only")
        with gr.Row():
            start = gr.Number(value=0, minimum=0, label="Start (seconds)")
            length = gr.Slider(3, 20, value=8, step=.5, label="Duration (seconds)")
        preview = gr.Button("Extract and listen")
        clip = gr.Audio(type="filepath", interactive=False, label="Reference for generation")
        confirm = gr.Checkbox(label="I hear only my own voice in this clip")
        text = gr.Textbox(lines=3, label="Words to speak")
        style = gr.Radio(list(STYLES), value="Natural", label="Delivery")
        transcript = gr.Textbox(label="Optional exact reference transcript for Natural delivery")
        generate = gr.Button("Generate speech", variant="primary")
        output = gr.Audio(label="Generated speech", interactive=False)
        source.change(lambda: (gr.Radio(choices=[], value=None), None, False), outputs=[times, clip, confirm])
        scan.click(lambda p: gr.Radio(choices=candidates(p), value=None), source, times)
        times.input(lambda t: t, times, start)
        preview.click(lambda *args: (extract(*args), False), [source, start, length], [clip, confirm])
        generate.click(render, [clip, confirm, text, style, transcript], output)
    app.launch(server_name="127.0.0.1", share=False, allowed_paths=[str(ROOT / "ui")])


if __name__ == "__main__":
    if sys.argv[1:] == ["fetch"]:
        engine(False)
    else:
        studio()

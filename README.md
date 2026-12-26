# Chatterbox Turbo on Windows

Download and extract the GitHub ZIP to a short, private path. It includes the original recording. Install Python 3.12 x64 with the Windows Python launcher. In the turbo folder run setup.bat once with internet access. It uses a separate CPU environment, checks the official weights and extracts 7.55 seconds at 01:01. Allow room for about 3 GB of weights plus Python dependencies and caches.

Edit turbo/script.txt in UTF-8, one short sentence per line. Run turbo/speak.bat to generate offline. Find the timestamped MP3 and WAV in turbo/output. Close other heavy apps on 8 GB machines. Keep the recording and outputs private. The following Linux instructions are for the separate VoxCPM2 engine.

# Voice Studio

Local CPU voice cloning using [VoxCPM2](https://github.com/OpenBMB/VoxCPM).
Run from the project directory on Linux with uv and FFmpeg.

1. Run `bash setup.sh` to install the Python 3.12 environment and fetch the model from Hugging Face. A successful exit means the model loaded. Retry after granting network access if blocked.
2. Run `.venv/bin/python -m unittest` for MP3 and prompt tests (requires FFmpeg with flite, synthesis mocked).
3. Run `.venv/bin/python voice.py` and use the local Gradio address. Audio preparation works before the model downloads. Generation uses the local cache only.

Upload the lesson, suggest times, select one and extract. Adjust the start and duration to keep complete phrases. Energy ranking cannot distinguish speakers or remove background noise. Listen and confirm that only your voice is present. Re-extract after changing times.

For similarity, try Natural with a verbatim transcript of the clip. For expression, clear the transcript and select a delivery. Compare the same short sentence across styles. Style cues are suggestions, not guarantees. CPU synthesis may take time.

The app retains uploaded and generated audio under .private/ui, ignored by Git. Stop the app before deleting local audio you no longer want. Keep the server private.

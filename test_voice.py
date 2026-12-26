import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import voice


class StudioTests(unittest.TestCase):
    def test_audio(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(voice, "MEDIA", Path(tmp)):
            path = Path(tmp) / "lesson.mp3"
            subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i",
                            "flite=text='Welcome to our English class. Let us learn how to express ourselves clearly. Today we will practice reading a story aloud and listen for changes in tone.':voice=slt",
                            str(path)], check=True)
            start = voice.candidates(path)[0]
            info = voice.sf.info(voice.extract(path, start, 8))
            self.assertEqual((info.channels, info.duration), (1, 8))
            with self.assertRaises(ValueError):
                voice.extract(path, 500, 8)

    def test_review(self):
        with self.assertRaises(ValueError):
            voice.render("clip.wav", False, "Hello", "Sad", "")

    def test_style(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(voice, "MEDIA", Path(tmp)), patch.object(voice, "engine") as engine:
            model = engine.return_value
            model.generate.return_value = voice.np.ones(4800) * .1
            model.tts_model.sample_rate = 48000
            voice.render("clip.wav", True, "Hello", "Sad", "")
            self.assertIn("sad", model.generate.call_args.kwargs["text"])
            voice.render("clip.wav", True, "Hello", "Natural", "Welcome")
            self.assertEqual(model.generate.call_args.kwargs["prompt_text"], "Welcome")

"""Run with python3 -m unittest -v."""
import io
import json
import subprocess
import tempfile
import unittest
import wave
from pathlib import Path
from unittest.mock import patch

from PIL import Image

import studio


class TestStudio(unittest.TestCase):
    def test_punctuation_and_quotes(self):
        self.assertEqual(studio.scenes("‘घर जाऊँ।’\nकहाँ?यहाँ!"), ["‘घर जाऊँ।’", "कहाँ?", "यहाँ!"])
        self.assertEqual(studio.scenes("३.५ किलो।"), ["३.५ किलो।"])
        self.assertEqual(len(studio.scenes(studio.DEMO)), 4)

    def test_script_limits(self):
        for bad in ["  ", "ए।"*161, "अ"*12001]:
            with self.assertRaises(ValueError):
                studio.scenes(bad)

    def test_timing(self):
        lines = ["ए।", "आज हामी घर जाँदै छौँ।"]
        frames = studio.timing(lines, studio.RATE*5)
        self.assertEqual(sum(frames), studio.FPS*5)
        self.assertIn("00:00:05,000", studio.subtitles(lines, frames))
        with self.assertRaises(ValueError):
            studio.timing(lines, 1)

    def test_local_writer(self):
        responses = [io.BytesIO(json.dumps(body).encode()) for body in
                     [{"data": [{"id":"local"}]}, {"choices":[{"message":{"content":"कथा।"}}]}]]
        with patch("studio.build_opener") as client:
            client.return_value.open.side_effect = responses
            self.assertEqual(studio.draft("गाउँ"), "कथा।")
            request = client.return_value.open.call_args.args[0]
            self.assertEqual(request.full_url,"http://127.0.0.1:4891/v1/chat/completions")
            self.assertEqual(json.loads(request.data)["model"], "local")

    def test_vertical_photo_and_recording(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)
            photo = path/"example.jpg"
            Image.new("RGB", (880,500), "#114d5b").save(photo)
            audio = path/"test.wav"
            with wave.open(str(audio),"wb") as track:
                track.setparams((1,2,studio.RATE,0,"NONE","NONE"))
                track.writeframes(bytes(4*studio.RATE))
            video = studio.render("नेपाली अक्षर।\nपरीक्षण।", path/"short", quality=360,
                                  vertical=True, photos=[photo], recording=audio)
            result = subprocess.check_output(["ffprobe","-v","error","-show_streams","-of","json",video])
            streams = json.loads(result)["streams"]
            self.assertEqual((streams[0]["width"],streams[0]["height"]),(360,640))
            self.assertEqual([s["codec_name"] for s in streams],["h264","aac"])
            self.assertAlmostEqual(float(streams[0]["duration"]), 2, places=2)
            self.assertIn("00:00:02,000", video.with_suffix(".srt").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()

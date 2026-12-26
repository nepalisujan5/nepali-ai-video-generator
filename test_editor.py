"""Loopback HTTP tests. No network service, camera or microphone needed."""
import base64
import io
import json
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.request import build_opener, ProxyHandler, Request

from PIL import Image

import studio


class TestEditor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = studio.ThreadingHTTPServer(("127.0.0.1", 0), studio.Editor)
        cls.server.state = {}
        cls.server.busy = threading.Lock()
        cls.base = f"http://127.0.0.1:{cls.server.server_port}"
        cls.http = build_opener(ProxyHandler({}))
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def post(self, path, body, origin=None):
        req = Request(self.base+path, json.dumps(body).encode(),
                      {"Origin": origin or self.base, "Content-Type":"application/json"})
        with self.http.open(req, timeout=5) as res:
            return json.load(res)

    def test_portrait_preview(self):
        data = self.post("/preview", dict(script=studio.DEMO, index=2, vertical=True, theme="auto"))
        self.assertEqual(data["count"],4)
        self.assertEqual(data["line"],studio.scenes(studio.DEMO)[2])
        with Image.open(io.BytesIO(base64.b64decode(data["image"]))) as frame:
            self.assertEqual(frame.size, (360,640))

    def test_external_origin(self):
        with self.assertRaises(HTTPError) as err:
            self.post("/render", {}, origin="https://example.org")
        self.assertEqual(err.exception.code,403)

    def test_preview_reads_only_selected_line(self):
        def fake(line, voice, target):
            target.write_bytes(b"fixture")
        with patch("studio.synthesize", side_effect=fake) as speak:
            data = self.post("/listen", dict(script="पहिलो। दोस्रो।",voice="sagar",index=1))
            self.assertEqual(speak.call_args.args[:2],("दोस्रो।","sagar"))
            self.assertEqual(base64.b64decode(data["mp3"]),b"fixture")

    def test_voice_input_rejected(self):
        with self.assertRaises(HTTPError) as err:
            self.post("/listen", dict(script="कथा।", voice="unknown", index=0))
        self.assertEqual(err.exception.code,400)

    def test_bad_wheel_never_installed(self):
        with tempfile.TemporaryDirectory() as tmp:
            info, target = Path(tmp)/"encoder.json", Path(tmp)/"ffmpeg"
            info.write_text(json.dumps({"url":"https://files.pythonhosted.org/example","sha256":"0"*64}))
            with patch.multiple(studio, FROZEN=True, ENCODER=target, WHEEL_INFO=info), \
                 patch("studio.encoder", return_value=None), \
                 patch("studio.urlopen", return_value=io.BytesIO(b"wrong file")):
                with self.assertRaisesRegex(ValueError, "does not match"):
                    studio.install_encoder()
                self.assertFalse(target.exists())


if __name__ == "__main__":
    unittest.main()

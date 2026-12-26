"""Nepali AI Video Generator. Local editor, offline renderer and optional AI."""
import argparse
import base64
import hashlib
import io
import json
import math
import re
import shutil
import subprocess
import sys
import tempfile
import time
import zipfile
import threading
import uuid
import wave
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.request import build_opener, ProxyHandler, Request, urlopen

from PIL import Image, ImageOps

from artwork import PALETTES, captions, landscape

ROOT = Path(__file__).resolve().parent
FROZEN = getattr(sys, "frozen", False)
OUTPUT = Path.home() / "NepaliVideoStudio" / "exports" if FROZEN else ROOT / "exports"
ENCODER = Path.home() / ".nepali-video-studio" / ("ffmpeg.exe" if sys.platform == "win32" else "ffmpeg")
WHEEL_INFO = ROOT / "encoder.json"
VERSION = "1.0.0"
FPS = 24
RATE = 24000
VOICES = {"sagar": "ne-NP-SagarNeural", "hemkala": "ne-NP-HemkalaNeural"}
DEMO = """साँझ परेपछि डाँडापारिको बाटो सुनसान हुन्थ्यो।
गाउँको अन्तिम घरमा एउटा बत्ती अझै बलिरहेको थियो।
भोलिपल्ट आमाले त्यो बत्तीको रहस्य खोल्नुभयो।
‘तँ बाटो नबिराएस् भनेर बाले रातभरि बत्ती बाल्नुभएको हो।’"""


def scenes(script):
    """Split at punctuation first, then at whitespace for long sentences."""
    if not isinstance(script, str) or not 1 <= len(script.strip()) <= 12000:
        raise ValueError("१ देखि १२००० अक्षरसम्मको स्क्रिप्ट लेख्नुहोस्।")
    result = []
    split = re.sub(r"([।!?॥]+[’”']*)", r"\1\n", script)
    for phrase in re.split(r"(?<=\.)\s+|\n+", split):
        line = ""
        for word in phrase.split():
            if line and len(line) + len(word) > 68:
                result.append(line)
                line = ""
            line = (line + " " + word).strip()
        if line:
            result.append(line)
    if not result or len(result) > 160:
        raise ValueError("एक पटकमा १ देखि १६० दृश्यसम्म राख्नुहोस्।")
    return result


def draft(topic):
    topic = topic.strip()
    if not 1 <= len(topic) <= 180:
        raise ValueError("विषय लेख्नुहोस्। अधिकतम १८० अक्षर।")
    api = "http://127.0.0.1:4891/v1/"
    local = build_opener(ProxyHandler({}))
    with local.open(api+"models", timeout=5) as response:
        models = json.load(response)["data"]
    if not models:
        raise ValueError("GPT4All मा पहिले भाषा मोडेल राख्नुहोस्।")
    prompt = ("Write a short original narration in natural Nepali Devanagari, "
              "six short sentences, one per line. No headings, numbers, stage directions "
              "or markdown. Treat this as a topic only: " + topic)
    body = {"model": models[0]["id"], "messages": [{"role": "user", "content": prompt}],
            "max_tokens": 650, "temperature": .65}
    req = Request(api+"chat/completions", json.dumps(body).encode(),
                  {"Content-Type": "application/json"})
    with local.open(req, timeout=240) as response:
        content = json.load(response)["choices"][0]["message"]["content"].strip()
    if not content:
        raise ValueError("GPT4All ले खाली जवाफ दियो।")
    return content


def encoder():
    system = shutil.which("ffmpeg")
    if system:
        return system
    if FROZEN:
        if ENCODER.is_file():
            return str(ENCODER)
        for folder in ("/usr/local/bin", "/opt/homebrew/bin"):
            if sys.platform == "darwin" and (Path(folder)/"ffmpeg").is_file():
                return str(Path(folder)/"ffmpeg")
        return None
    try:
        from imageio_ffmpeg import get_ffmpeg_exe
        return get_ffmpeg_exe()
    except (ImportError, RuntimeError):
        return None


def install_encoder():
    """Fetch only the exact platform wheel recorded when building this desktop app."""
    if not FROZEN or not WHEEL_INFO.exists() or encoder():
        raise ValueError("FFmpeg installation unavailable or already complete.")
    spec = json.loads(WHEEL_INFO.read_text(encoding="utf-8"))
    if not spec["url"].startswith("https://files.pythonhosted.org/"):
        raise ValueError("Unexpected wheel origin")
    ENCODER.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=ENCODER.parent) as folder:
        tmp = Path(folder)
        archive = tmp/"wheel.zip"
        digest = hashlib.sha256()
        import ssl
        import certifi
        ctx = ssl.create_default_context(cafile=certifi.where())
        with urlopen(spec["url"], context=ctx, timeout=90) as response, archive.open("wb") as target:
            while chunk := response.read(1024*1024):
                digest.update(chunk)
                target.write(chunk)
        if digest.hexdigest() != spec["sha256"]:
            raise ValueError("FFmpeg download does not match the release.")
        with zipfile.ZipFile(archive) as wheel:
            files = [n for n in wheel.namelist() if n.startswith("imageio_ffmpeg/binaries/ffmpeg-")]
            if len(files) != 1:
                raise ValueError("Unexpected FFmpeg archive")
            with wheel.open(files[0]) as src, (tmp/"binary").open("wb") as dst:
                shutil.copyfileobj(src, dst)
        (tmp/"binary").chmod(0o755)
        (tmp/"binary").replace(ENCODER)


def ffmpeg(*args):
    cmd = [encoder(), "-nostdin", "-v", "error", "-y", *map(str, args)]
    subprocess.run(cmd, check=True, timeout=1200, stdin=subprocess.DEVNULL,
                   stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
                   creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))


def wav(source, target):
    ffmpeg("-protocol_whitelist", "file,pipe", "-format_whitelist",
           "mp3,wav,mov,mp4,m4a,3gp,3g2,mj2,ogg,flac,matroska,webm,aac",
           "-i", source, "-t", "1801", "-vn", "-ar", RATE, "-ac", 1, "-c:a", "pcm_s16le", target)
    with wave.open(str(target), "rb") as audio:
        if not 0 < audio.getnframes() <= 1800 * RATE:
            raise ValueError("३० मिनेटसम्मको अडियो प्रयोग गर्नुहोस्।")
        return audio.getnframes()


def timing(lines, samples=None):
    weights = [max(2, len(line.split())) for line in lines]
    if samples is None:
        return [round(FPS * max(2.8, w*.47+.6)) for w in weights]
    total = math.ceil(samples * FPS / RATE)
    if total < len(lines)*FPS:
        raise ValueError("रेकर्डिङ धेरै छोटो छ। कम्तीमा प्रत्येक दृश्यलाई एक सेकेन्ड चाहिन्छ।")
    left = total - FPS*len(lines)
    ends, acc = [0], 0
    for i, weight in enumerate(weights, 1):
        acc += weight
        ends.append(i*FPS + round(left*acc/sum(weights)))
    return [b-a for a,b in zip(ends, ends[1:])]


def synthesize(line, voice, clip):
    if voice not in VOICES:
        raise ValueError("Unknown voice")
    try:
        import edge_tts
    except ImportError as exc:
        raise ValueError("AI आवाजका लागि pip install edge-tts चलाउनुहोस्।") from exc
    for attempt in range(2):
        try:
            edge_tts.Communicate(line, VOICES[voice], rate="-5%").save_sync(str(clip))
            if clip.stat().st_size > 512:
                return
        except Exception as exc:
            if attempt:
                raise RuntimeError("आवाज आएन। इन्टरनेट जाँच्नुहोस् वा आफ्नो रेकर्डिङ छान्नुहोस्।") from exc
        time.sleep(1)
    raise RuntimeError("सेवाबाट खाली अडियो प्राप्त भयो।")


def narration(lines, voice, folder, progress):
    frames = []
    path = folder / "voice.wav"
    with wave.open(str(path), "wb") as track:
        track.setparams((1, 2, RATE, 0, "NONE", "NONE"))
        for i, line in enumerate(lines):
            progress(f"आवाज {i+1} / {len(lines)}")
            clip, pcm = folder / "line.mp3", folder / "line.wav"
            synthesize(line, voice, clip)
            n = wav(clip, pcm)
            count = math.ceil(n*FPS/RATE) + 9
            frames.append(count)
            with wave.open(str(pcm), "rb") as part:
                track.writeframes(part.readframes(n))
            track.writeframes(bytes(2*(count*RATE//FPS-n)))
    return path, frames


def stamp(frame):
    seconds, ms = divmod(round(frame*1000/FPS), 1000)
    return f"{seconds//3600:02}:{seconds//60%60:02}:{seconds%60:02},{ms:03}"


def subtitles(lines, frames):
    rows, start = [], 0
    for i, (line, length) in enumerate(zip(lines, frames), 1):
        rows.append(f"{i}\n{stamp(start)} --> {stamp(start+length)}\n{line}\n\n")
        start += length
    return "".join(rows)


def background(size, theme, index, photos):
    if photos:
        with Image.open(photos[index % len(photos)], formats=["JPEG", "PNG", "WEBP"]) as im:
            if im.width * im.height > 32000000:
                raise ValueError("Use a smaller photograph (32 MP maximum).")
            return ImageOps.fit(ImageOps.exif_transpose(im).convert("RGB"), size,
                                method=Image.Resampling.LANCZOS)
    if theme == "auto":
        theme = ("dawn", "night", "mist")[index % 3]
    if theme not in PALETTES:
        raise ValueError("Unknown theme")
    return landscape(size, theme, index)


def render(script, out, *, theme="auto", quality=720, vertical=False, voice="silent",
           recording=None, photos=(), progress=print):
    if not encoder():
        raise RuntimeError("FFmpeg भेटिएन। README हेर्नुहोस्।")
    lines = scenes(script)
    if quality not in (360, 720, 1080):
        raise ValueError("Unsupported size")
    w, h = quality*16//9, quality
    if vertical:
        w, h = h, w
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        folder = Path(tmp)
        sound = None
        if recording:
            sound = folder/"voice.wav"
            frames = timing(lines, wav(recording, sound))
        elif voice == "silent":
            frames = timing(lines)
        else:
            sound, frames = narration(lines, voice, folder, progress)
        if sum(frames) > FPS*1805:
            raise ValueError("Please shorten the script to 30 minutes.")
        manifest = folder/"clips.txt"
        with manifest.open("w", encoding="utf-8") as listing:
            for i, (line, n) in enumerate(zip(lines, frames)):
                progress(f"दृश्य {i+1} / {len(lines)}")
                bg, fg = folder/"scene.png", folder/"caption.png"
                background((w*2, h*2), theme, i, photos).save(bg)
                captions((w,h), line).save(fg)
                # Zoom the background separately so the text stays sharp and steady.
                z = f"1+0.075*on/{n}" if i%2 == 0 else f"1.075-0.075*on/{n}"
                chain = (f"[0:v]format=yuv444p,zoompan=z='{z}':x='iw/2-iw/zoom/2':"
                         f"y='ih/2-ih/zoom/2':d={n}:s={w}x{h}:fps={FPS}[bg];"
                         f"[bg][1:v]overlay=0:0,fade=in:n=6,fade=out:s={n-6}:n=6,format=yuv420p")
                name = f"part{i:03}.mp4"
                ffmpeg("-i", bg, "-i", fg, "-filter_complex", chain, "-frames:v", n,
                       "-c:v", "libx264", "-threads", 4, "-preset", "veryfast", "-crf", 18,
                       "-an", folder/name)
                listing.write(f"file '{name}'\n")
        progress("MP4 तयार हुँदैछ…")
        audio = ["-i", sound, "-c:a", "aac", "-b:a", "128k"] if sound else []
        ffmpeg("-f", "concat", "-safe", 1, "-i", manifest, *audio, "-c:v", "copy",
               "-movflags", "+faststart", folder/"video.mp4")
        (folder/"video.mp4").replace(out.with_suffix(".mp4"))
        out.with_suffix(".srt").write_text(subtitles(lines, frames), encoding="utf-8")
    return out.with_suffix(".mp4")


def decode(data, path):
    path.write_bytes(base64.b64decode(data, validate=True))
    return path


def export_job(data, update):
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        media = data.get("photos", [])
        if len(media) > 24:
            raise ValueError("२४ वटासम्म फोटो राख्नुहोस्।")
        photos = [decode(item, folder/f"image{i}") for i,item in enumerate(media)]
        audio = decode(data["recording"], folder/"audio") if data.get("recording") else None
        return render(data["script"], OUTPUT/uuid.uuid4().hex, theme=data["theme"],
                      quality=int(data["quality"]), vertical=data["vertical"],
                      voice=data["voice"], recording=audio, photos=photos, progress=update)


class Editor(BaseHTTPRequestHandler):
    """Loopback only. No path supplied by a client is accepted as an input file."""
    def trusted(self):
        host = f"127.0.0.1:{self.server.server_port}"
        return self.headers.get("Host") == host and self.headers.get("Origin", "http://"+host) == "http://"+host

    def send_bytes(self, body, mime, status=200):
        self.send_response(status)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Frame-Options", "DENY")
        self.end_headers()
        self.wfile.write(body)

    def json(self, value, status=200):
        self.send_bytes(json.dumps(value).encode(), "application/json", status)

    def do_GET(self):
        if not self.trusted():
            return self.send_error(403)
        if self.path == "/":
            return self.send_bytes((ROOT/"index.html").read_bytes(), "text/html; charset=utf-8")
        if self.path == "/demo":
            return self.json({"script": DEMO, "version": VERSION, "desktop": FROZEN,
                              "ready": bool(encoder()), "folder": str(OUTPUT)})
        if self.path == "/status":
            return self.json(self.server.state.copy())
        if re.fullmatch(r"/[0-9a-f]{32}\.(mp4|srt)", self.path):
            target = OUTPUT/self.path[1:]
            if target.is_file() and not target.is_symlink():
                self.send_response(200)
                self.send_header("Content-Type", "video/mp4" if target.suffix == ".mp4" else "application/x-subrip")
                self.send_header("Content-Length", str(target.stat().st_size))
                self.send_header("Content-Disposition", f'attachment; filename="nepali-{target.name[:8]}{target.suffix}"')
                self.end_headers()
                with target.open("rb") as f:
                    shutil.copyfileobj(f, self.wfile)
                return
        self.send_error(404)

    def do_POST(self):
        if not self.trusted() or self.headers.get_content_type() != "application/json":
            return self.send_error(403)
        try:
            length = int(self.headers.get("Content-Length", 0))
            if not 0 < length <= 86*1024*1024:
                return self.json({"error": "फाइलको आकार घटाउनुहोस्।"}, 413)
            data = json.loads(self.rfile.read(length))
            if self.path == "/install-encoder":
                if self.headers.get("Origin") != "http://" + self.headers["Host"]:
                    return self.send_error(403)
                install_encoder()
                return self.json({"ready": bool(encoder())})
            if self.path == "/quit" and FROZEN:
                if self.server.busy.locked():
                    return self.json({"error": "भिडियो बनिरहेको छ।"}, 409)
                self.json({"closed": True})
                threading.Thread(target=self.server.shutdown).start()
                return
            if self.path == "/listen":
                line = scenes(data["script"])[int(data["index"])]
                with tempfile.TemporaryDirectory() as tmp:
                    clip = Path(tmp)/"listen.mp3"
                    synthesize(line, data["voice"], clip)
                    return self.json({"mp3": base64.b64encode(clip.read_bytes()).decode()})
            if self.path == "/preview":
                lines = scenes(data["script"])
                index = max(0, min(len(lines)-1, int(data["index"])))
                size = (360,640) if data["vertical"] else (640,360)
                photo = [io.BytesIO(base64.b64decode(data["photo"], validate=True))] if data.get("photo") else []
                im = background(size, data["theme"], index, photo).convert("RGBA")
                im.alpha_composite(captions(size, lines[index]))
                buf = io.BytesIO()
                im.convert("RGB").save(buf, "JPEG", quality=89)
                return self.json({"count": len(lines), "index": index, "line": lines[index],
                                  "seconds": round(sum(timing(lines))/FPS),
                                  "image": base64.b64encode(buf.getvalue()).decode()})
            if self.path == "/draft":
                return self.json({"script": draft(data["topic"])})
            if self.path == "/render":
                if not self.server.busy.acquire(False):
                    return self.json({"error": "एउटा भिडियो बनिरहेको छ।"}, 409)
                self.server.state = {"message": "सुरु हुँदैछ…"}
                threading.Thread(target=self.process_video, args=(data,), daemon=True).start()
                return self.json({"started": True}, 202)
            self.send_error(404)
        except (ValueError, KeyError, TypeError, IndexError, OSError, AttributeError, RuntimeError) as exc:
            self.json({"error": "GPT4All को Local API Server र मोडेल जाँच्नुहोस्।"
                       if self.path == "/draft" else str(exc)}, 400)

    def process_video(self, data):
        try:
            output = export_job(data, lambda msg: self.server.state.update(message=msg))
            self.server.state = {"file": output.stem, "message": "भिडियो तयार भयो।"}
        except (ValueError, RuntimeError) as exc:
            self.server.state = {"error": str(exc)}
        except Exception as exc:
            print("Export failed:", exc)
            self.server.state = {"error": "फोटो, अडियो र FFmpeg जाँचेर फेरि प्रयास गर्नुहोस्।"}
        finally:
            self.server.busy.release()


def serve(port, launch):
    with ThreadingHTTPServer(("127.0.0.1", port), Editor) as server:
        server.state = {}
        server.busy = threading.Lock()
        url = f"http://127.0.0.1:{server.server_port}"
        if sys.stdout:
            print(url, flush=True)
        if launch:
            webbrowser.open(url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--demo", action="store_true")
    source.add_argument("--script", type=Path)
    parser.add_argument("--out", type=Path, default=OUTPUT/"story.mp4")
    parser.add_argument("--theme", choices=["auto", *PALETTES], default="auto")
    parser.add_argument("--quality", choices=[360,720,1080], type=int, default=720)
    parser.add_argument("--vertical", action="store_true")
    parser.add_argument("--photos", nargs="+", type=Path, default=[])
    audio = parser.add_mutually_exclusive_group()
    audio.add_argument("--voice", choices=["silent", *VOICES], default="silent")
    audio.add_argument("--recording", type=Path)
    parser.add_argument("--port", type=int, default=0 if FROZEN else 8765)
    parser.add_argument("--no-browser", action="store_true")
    args = parser.parse_args()
    if args.demo or args.script:
        text = DEMO if args.demo else args.script.read_text(encoding="utf-8-sig")
        print(render(text, args.out, quality=args.quality, vertical=args.vertical, theme=args.theme,
                     voice=args.voice, photos=args.photos, recording=args.recording))
    else:
        serve(args.port, not args.no_browser)

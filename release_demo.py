"""Generate real UI screenshots and validate both narration tracks for a release."""
import json
import subprocess
import threading
from array import array
from pathlib import Path

import studio
from playwright.sync_api import sync_playwright


def screenshots():
    server = studio.ThreadingHTTPServer(("127.0.0.1", 0), studio.Editor)
    server.busy = threading.Lock()
    server.state = {}
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        with sync_playwright() as runtime:
            browser = runtime.chromium.launch()
            page = browser.new_page(viewport={"width": 1360, "height": 940})
            page.goto(f"http://127.0.0.1:{server.server_port}")
            page.get_by_text("दृश्य 1 / 4").wait_for(timeout=15000)
            page.click("#next")
            page.wait_for_function("document.querySelector('#caption').textContent.includes('बत्ती')")
            page.wait_for_function("document.querySelector('#image').naturalWidth===640")
            page.screenshot(path="release/Studio.png", full_page=True)
            page.select_option("#ratio", "tall")
            page.wait_for_function("document.querySelector('#image').naturalWidth===360")
            page.screenshot(path="release/Shorts.png", full_page=True)
            page.select_option("#quality", "360")
            page.fill("#script", "नमस्ते नेपाल।")
            page.click("#render")
            page.locator("#results a").first.wait_for(timeout=60000)
            assert page.locator("#results a").count()==2
            browser.close()
    finally:
        server.shutdown()
        server.server_close()


def validate(video):
    raw = subprocess.check_output(["ffprobe","-v","error","-show_streams","-of","json",video])
    streams = json.loads(raw)["streams"]
    picture = next(s for s in streams if s["codec_name"]=="h264")
    voice = next(s for s in streams if s["codec_name"]=="aac")
    diff = abs(float(picture["duration"])-float(voice["duration"]))
    pcm = array("h", subprocess.check_output(["ffmpeg","-v","error","-i",video,
                "-vn","-ac","1","-ar","16000","-f","s16le","-"]))
    rms = (sum(x*x for x in pcm)/max(1,len(pcm)))**.5
    print(video, "duration", picture["duration"], "AV drift", diff, "RMS", rms)
    if rms < 30 or diff > .25 or len(pcm)<16000:
        raise ValueError("Check narration or sync before publishing")


if __name__ == "__main__":
    Path("release").mkdir(exist_ok=True)
    screenshots()
    for voice, vertical in [("sagar", False), ("hemkala", True)]:
        path = studio.render(studio.DEMO, Path("release")/voice.capitalize(),
                             voice=voice, vertical=vertical, quality=720)
        validate(path)

# Nepali AI Video Generator

**नेपाली भिडियो स्टुडियो** · Write in Nepali, preview scenes and export a subtitled MP4 for YouTube or Shorts.

स्थानीय कम्प्युटरमा नेपाली कथा लेख्नुहोस्। आफ्नो फोटो र रेकर्डिङ राख्नुहोस् वा दृश्यका लागि तयार हिमाली चित्र छान्नुहोस्। हरेक वाक्यलाई छुट्टै दृश्यमा राखेर यो एपले भिडियो र नेपाली सबटाइटल बनाउँछ।

| Input | What happens |
| --- | --- |
| Nepali script | Sentence splitting, Devanagari shaping, timed captions and a separate UTF-8 SRT |
| A topic, optionally | A local GPT4All model drafts narration for you to review |
| Photos or illustrated backgrounds | Center crop, slow camera moves and fades in 16:9 or 9:16 |
| Audio | Silent by default, uploaded narration, or optional online Nepali speech |
| Export | H.264 MP4 at 24 fps with 360p, 720p or 1080p short edge and AAC when audio is present |

The renderer animates photos or procedural landscapes. It does not synthesize live-action footage. You can make your first video without a model, API key or cloud account.

## छिटो सुरु गर्ने तरिका · macOS

1. [ZIP डाउनलोड गर्नुहोस्](https://github.com/nepalisujan5/nepali-ai-video-generator/archive/refs/heads/main.zip) र खोल्नुहोस्।
2. Python 3.10 वा माथि र FFmpeg चाहिन्छ। Terminal मा `cd ` लेखेर खोलिएको फोल्डर तान्नुहोस् र Enter थिच्नुहोस्।
3. `bash Start.command` चलाउनुहोस्। पहिलो पटक इन्टरनेटबाट आवश्यक Python प्याकेजहरू यही फोल्डरको `.venv` मा राखिन्छन्।
4. ब्राउजरमा खुलेको सम्पादकमा नमुना हेर्नुहोस्। **भिडियो बनाउनुहोस्** थिच्नुहोस्। पहिलो परीक्षणका लागि **360p** र **आवाज बिना** छान्दा छिटो हुन्छ।
5. MP4 र SRT फाइलहरू `exports/` मा भेटिन्छन्। काम सकिएपछि Terminal मा Control+C थिच्नुहोस्।

**देवनागरी अक्षर देखिएन भने** [Noto Sans Devanagari](https://fonts.google.com/noto/specimen/Noto+Sans+Devanagari) को Bold फन्ट स्थापना गर्नुहोस् वा तल देखाएजस्तै फन्टको बाटो दिनुहोस्।

## Manual setup

Install [Python](https://www.python.org/downloads/) 3.10+ and [FFmpeg](https://ffmpeg.org/download.html) with libx264 and ffprobe. Use a recent Pillow wheel with libraqm. On Debian or Ubuntu, install the system packages with `sudo apt install python3-venv ffmpeg fonts-noto-core`. On macOS with Homebrew, use `brew install ffmpeg` if needed.

Run in the unzipped project folder on macOS or Linux.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python studio.py
```

Open [the local editor](http://127.0.0.1:8765) if it does not open automatically. Keep the terminal running during export. Opening index.html directly will not start the renderer. Use `--port 8877` if the default port is busy.

For offline rendering you can install Pillow alone instead of requirements.txt. To select a specific font, set its full path before launching the app.

```sh
export NEPALI_FONT="/path/to/NotoSansDevanagari-Bold.ttf"
python studio.py
```

## From a script to a video

- **Write.** Put each sentence on a new line. Danda (।), questions and exclamations also start new scenes. Long lines split at spaces. Preview with the arrow buttons.
- **Illustrate.** Use the built-in landscapes or select JPEG, PNG or WebP photos. Photos repeat in selection order. To avoid cropping important details, match your photos to the chosen aspect ratio.
- **Record.** Choose आफ्नै रेकर्डिङ for one narration track. Timings are estimated from word counts and the track duration. This mode does not align individual words. Check the SRT before publication.
- **Export.** The editor accepts up to 24 photos, 60 MiB of combined media, 12,000 script characters, 160 scenes and about 30 minutes per render. Use one editor tab and render one project at a time. The script is not auto-saved. Keep a separate copy of your text.

### Optional AI

**Local scripts.** Enable the [GPT4All local API server](https://docs.gpt4all.io/gpt4all_api_server/home.html) on port 4891. Install a model that writes Nepali. The app chooses the first model returned by `/v1/models` and sends the topic to `/v1/chat/completions`. Expand **विषयबाट AI मस्यौदा बनाउनुहोस्**, enter a topic and click **लेख्नुहोस्**. Review the draft, especially names, dates and historical claims.

**Neural voices.** Selecting सागर or हेमकला sends the script sentence by sentence to Microsoft's online speech service through [edge-tts](https://github.com/rany2/edge-tts) at export. Voice availability depends on the service. Each clip is measured before timing its scene. Use your own recording or silent export for private text. Photos and local recordings stay on your machine.

## Command line

```sh
python studio.py --demo --quality 360 --out exports/demo.mp4
python studio.py --script story.txt --vertical --theme night --voice sagar --out exports/short.mp4
python studio.py --script story.txt --photos a.jpg b.png --recording story.wav --quality 1080 --out exports/story.mp4
python studio.py --help
```

Use a UTF-8 text file. Reusing an output name replaces the previous MP4 and SRT. The editor generates unique filenames. Run the server only on your own machine and use media you trust and have permission to publish.

## Development

```sh
python -m unittest -v
```

Tests cover punctuation, limits, frame timing, a mocked GPT4All response and real vertical FFmpeg export from a generated photo and silent WAV. They need no network. Live model output and online speech require separate checks.

Contributions are welcome. For a rendering issue, include the OS, Python version, FFmpeg version, font name and a short non-private sentence that reproduces the problem. For a code change, add or update a test and explain how you checked the output.

[MIT license](LICENSE) for project code. External models, online services, fonts and supplied media retain their own terms.

# नेपाली भिडियो स्टुडियो · Nepali AI Video Generator

**एक नेपाली कथा लेख्नुहोस्। आवाज र फोटो छान्नुहोस्। YouTube वा Shorts का लागि भिडियो बनाउनुहोस्।**

[Download v1.0.0](https://github.com/nepalisujan5/nepali-ai-video-generator/releases/tag/v1.0.0) · [Watch the demo](https://github.com/nepalisujan5/nepali-ai-video-generator/releases/download/v1.0.0/Sagar.mp4) · [Feedback / सुझाव](https://github.com/nepalisujan5/nepali-ai-video-generator/issues/new?template=feedback.yml) · [Test runs](https://github.com/nepalisujan5/nepali-ai-video-generator/actions/workflows/checks.yml)

Turn Nepali text into a captioned MP4 with photos or hand-coded Himalayan landscapes. The desktop app opens a local editor in your browser. Use your own voice recording or try two online Nepali voices. No API key is needed for the editor.

![Nepali editor showing a moonlit landscape and a Devanagari caption](https://github.com/nepalisujan5/nepali-ai-video-generator/releases/download/v1.0.0/Studio.png)

## १ · आफ्नो कम्प्युटर छान्नुहोस्

| Computer | Download | After extracting the ZIP |
| --- | --- | --- |
| Mac with Intel | [Mac Intel](https://github.com/nepalisujan5/nepali-ai-video-generator/releases/download/v1.0.0/NepaliVideoStudio-Mac-Intel.zip) | Open NepaliVideoStudio.app |
| Mac with M-series chip | [Mac Apple Silicon](https://github.com/nepalisujan5/nepali-ai-video-generator/releases/download/v1.0.0/NepaliVideoStudio-Mac-AppleSilicon.zip) | Open NepaliVideoStudio.app |
| Windows 64-bit | [Windows x64](https://github.com/nepalisujan5/nepali-ai-video-generator/releases/download/v1.0.0/NepaliVideoStudio-Windows-x64.zip) | Open NepaliVideoStudio.exe inside its folder |
| Linux or Python users | [Source code](https://github.com/nepalisujan5/nepali-ai-video-generator/archive/refs/heads/main.zip) | Follow the source setup below |

Desktop packages include Python and a Devanagari font. If FFmpeg is missing, click the download button once to install the encoder from a verified imageio-ffmpeg 0.6.0 wheel on PyPI. The encoder goes into `~/.nepali-video-studio`. Desktop builds are not publisher-signed or notarized. If your operating system blocks a build, use the Python source setup. Release checksums are in [SHA256SUMS.txt](https://github.com/nepalisujan5/nepali-ai-video-generator/releases/download/v1.0.0/SHA256SUMS.txt).

## २ · पहिलो भिडियो बनाउनुहोस्

1. **नमुना** खोल्नुहोस् वा आफ्नो नेपाली कथा लेख्नुहोस्। **सेभ गर्नुहोस्** ले स्क्रिप्ट TXT फाइलमा राख्छ। **खोल्नुहोस्** बाट फेरि पढ्न सकिन्छ।
2. फोटो नछाने हिमाली चित्र देखिन्छ। फोटो छाने ती फोटो क्रमैसँग देखिन्छन्। बायाँ र दायाँ तीरले हरेक दृश्य हेर्नुहोस्।
3. सागर वा हेमकला छानेपछि **यो दृश्यको आवाज सुन्नुहोस्** थिच्नुहोस्। यो बटनले छानेको दृश्यको पाठ मात्र Microsoft को अनलाइन सेवामा पठाउँछ। AI आवाजसहित भिडियो बनाउँदा पूरै स्क्रिप्ट पठाइन्छ। निजी कथाका लागि आफ्नै रेकर्डिङ छान्नुहोस्।
4. YouTube का लागि **16:9** वा Shorts का लागि **9:16** छान्नुहोस्। पहिले 360p मा हेरेर अन्तिम भिडियो 720p वा 1080p मा बनाउनुहोस्।
5. **भिडियो बनाउनुहोस्** थिचेपछि MP4 र SRT डाउनलोड गर्न सकिन्छ। डेस्कटप एपले होम फोल्डरको `NepaliVideoStudio/exports/` मा पनि फाइल राख्छ। काम सकेपछि **बन्द गर्नुहोस्** थिच्नुहोस्।

| वास्तविक नमुना | भिडियो | सबटाइटल | सम्पादक |
| --- | --- | --- | --- |
| सागर · 16:9 | [MP4](https://github.com/nepalisujan5/nepali-ai-video-generator/releases/download/v1.0.0/Sagar.mp4) | [SRT](https://github.com/nepalisujan5/nepali-ai-video-generator/releases/download/v1.0.0/Sagar.srt) | [Screenshot](https://github.com/nepalisujan5/nepali-ai-video-generator/releases/download/v1.0.0/Studio.png) |
| हेमकला · 9:16 | [MP4](https://github.com/nepalisujan5/nepali-ai-video-generator/releases/download/v1.0.0/Hemkala.mp4) | [SRT](https://github.com/nepalisujan5/nepali-ai-video-generator/releases/download/v1.0.0/Hemkala.srt) | [Screenshot](https://github.com/nepalisujan5/nepali-ai-video-generator/releases/download/v1.0.0/Shorts.png) |

## ३ · नेपाली भिडियो बनाउने साथीहरूलाई निमन्त्रणा

आफ्नो कम्प्युटरमा छोटो कथा बनाएर हेर्नुहोस्। कुन शब्दको उच्चारण, अक्षर वा भिडियोमा समस्या आयो? [यहाँ अनुभव लेख्नुहोस्](https://github.com/nepalisujan5/nepali-ai-video-generator/issues/new?template=feedback.yml)। सुझाव सार्वजनिक हुन्छ। निजी फोटो, इमेल, पासवर्ड वा गोप्य स्क्रिप्ट नराख्नुहोस्।

## How it works

| Input | What happens |
| --- | --- |
| Nepali script | Sentence splitting, Devanagari shaping, timed captions and a separate UTF-8 SRT |
| A topic, optionally | A local GPT4All model drafts narration for you to review |
| Photos or illustrated backgrounds | Center crop, slow camera moves and fades in 16:9 or 9:16 |
| Audio | Silent by default, uploaded narration, or optional online Nepali speech |
| Export | H.264 MP4 at 24 fps with 360p, 720p or 1080p short edge and AAC when audio is present |

The renderer animates photos or procedural landscapes. It does not synthesize live-action footage. You can make your first video without a model, API key or cloud account.

## Source setup

With Python 3.10+ installed, open the extracted folder. On Windows run `Start-Windows.bat`. On macOS open Terminal in the folder and run `bash Start.command`. The launchers install Python packages in a project-local virtual environment. Internet access is needed for the first setup.

**देवनागरी अक्षर देखिएन भने** [Noto Sans Devanagari](https://fonts.google.com/noto/specimen/Noto+Sans+Devanagari) को Bold फन्ट स्थापना गर्नुहोस् वा तल देखाएजस्तै फन्टको बाटो दिनुहोस्।

## Manual setup

Install [Python](https://www.python.org/downloads/) 3.10+. Rendering uses system FFmpeg if available, then the imageio-ffmpeg wheel. For development tests, install [FFmpeg](https://ffmpeg.org/download.html) with libx264 and ffprobe. If the Pillow wheel lacks libraqm, the editor uses HarfBuzz and FreeType for Nepali captions. On Debian or Ubuntu, install the system packages with `sudo apt install python3-venv ffmpeg fonts-noto-core`. On macOS with Homebrew, use `brew install ffmpeg` if needed.

Run in the unzipped project folder on macOS or Linux.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python studio.py
```

Open [the local editor](http://127.0.0.1:8765) if it does not open automatically. Keep the terminal running during export. Opening index.html directly will not start the renderer. Use `--port 8877` if the default port is busy.

For offline rendering with system FFmpeg, you can install Pillow, uharfbuzz and freetype-py alone. To select a specific font, set its full path before launching the app.

```sh
export NEPALI_FONT="/path/to/NotoSansDevanagari-Bold.ttf"
python studio.py
```

## From a script to a video

- **Write.** Put each sentence on a new line. Danda (।), questions and exclamations also start new scenes. Long lines split at spaces. Preview with the arrow buttons.
- **Illustrate.** Use the built-in landscapes or select JPEG, PNG or WebP photos. Photos repeat in selection order. To avoid cropping important details, match your photos to the chosen aspect ratio.
- **Record.** Choose आफ्नै रेकर्डिङ for one narration track. Timings are estimated from word counts and the track duration. This mode does not align individual words. Check the SRT before publication.
- **Export.** The editor accepts up to 24 photos, 60 MiB of combined media, 12,000 script characters, 160 scenes and about 30 minutes per render. Use one editor tab and render one project at a time. The script is not auto-saved. Save a TXT copy before exiting. The TXT file contains the script only.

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

Tests cover punctuation, frame timing, the local HTTP editor, speech preview routing, encoder integrity, a mocked GPT4All response and real vertical FFmpeg export from a generated photo and silent WAV. Install the project requirements before testing. They need no network. Live model output and online speech require separate checks. The release workflow captures the editor in Chromium, measures both narrated exports and runs a packaged render on each target platform. Voice quality still needs human review.

Contributions are welcome. For a rendering issue, include the OS, Python version, FFmpeg version, font name and a short non-private sentence that reproduces the problem. For a code change, add or update a test and explain how you checked the output.

[MIT license](LICENSE) for project code. External models, online services, fonts and supplied media retain their own terms.

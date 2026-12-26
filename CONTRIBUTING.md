# Help improve Nepali Video Studio

## Try a short story

Make a 360p clip before testing a longer script. One public sample you can use is “आज बिहान झ्यालबाट हिमाल देखियो। तिमीले पनि देख्यौ?” Check the conjunct in झ्याल, punctuation, word breaks and the final subtitle. Try the same script in Shorts mode.

[Share feedback in Nepali or English](https://github.com/nepalisujan5/nepali-ai-video-generator/issues/new?template=feedback.yml). Include your app version, operating system, what you tried, expected behavior and actual result. For pronunciation issues include the voice and a short public phrase. Remove names and private paths from screenshots. Never attach credentials, private scripts or personal photos.

## Review a report

1. Confirm the smallest reproducible example and identify the affected platform.
2. Check for an existing report. Link duplicates and record the affected version.
3. Prioritize data loss, failed exports, broken captions and accessibility issues.
4. Add a regression test when possible. Confirm the fix on the affected platform and post the result on the original issue when authorized.
5. For each release, summarize user-visible changes and remaining limitations. Invite the reporter to check the fix.

## Code changes

- Start from the current main branch and use a focused pull request.
- Install project requirements, FFmpeg and ffprobe. Use a Devanagari font.
- Run `python -m unittest -v`. Keep tests offline, with artificial inputs or public fixtures.
- For UI changes, show landscape and portrait previews. For timing changes, compare MP4 duration with the final SRT timestamp.
- The Studio checks workflow runs tests for pull requests. A manually requested voice check sends a short public sample to Microsoft.
- Never commit exports, environment files, private assets or tokens. Describe new dependencies and any network calls.

# Wayword-Audio

Static Neural TTS MP3 audio CDN for [Wayword](https://waywordatlas.com/), hosted via GitHub Pages.

## Contents

**45,808 MP3 clips** (3,272 words + 3,272 contextual example sentences × 7 languages):

| Language | Code | Neural Voice | Clips |
| :--- | :---: | :--- | ---: |
| English | `en` | `en-US-JennyNeural` | 6,544 |
| German | `de` | `de-DE-KatjaNeural` | 6,544 |
| French | `fr` | `fr-FR-DeniseNeural` | 6,544 |
| Spanish | `es` | `es-ES-ElviraNeural` | 6,544 |
| Italian | `it` | `it-IT-ElsaNeural` | 6,544 |
| Portuguese | `pt` | `pt-PT-DuarteNeural` | 6,544 |
| Japanese | `ja` | `ja-JP-NanamiNeural` | 6,544 |

## URL Layout

- **Word clip:** `https://spekachu.github.io/Wayword-Audio/audio/{lang}/w/{word_id}.mp3`
- **Example sentence clip:** `https://spekachu.github.io/Wayword-Audio/audio/{lang}/ex/{word_id}.mp3`

## Regenerating / Adding New Words

`generate_audio.py` is resumable and automatically skips existing non-empty `.mp3` files:

```bash
pip install edge-tts
# Full resumable pass
python3 generate_audio.py --langs ja de en fr es it pt --concurrency 24
# Only generate a new vocab wave
python3 generate_audio.py --min-id 3231 --concurrency 24
# Only regenerate specific edited IDs (delete old MP3s first)
python3 generate_audio.py --langs de --ids 2757,2831,2839,2917
```

# Wayword-Audio

Static Neural TTS MP3 audio CDN for [Wayword](https://waywordatlas.com/), hosted via GitHub Pages.

## Contents

**42,532 MP3 clips** (3,038 words + 3,038 contextual example sentences × 7 languages):

| Language | Code | Neural Voice | Clips |
| :--- | :---: | :--- | ---: |
| English | `en` | `en-US-JennyNeural` | 6,076 |
| German | `de` | `de-DE-KatjaNeural` | 6,076 |
| French | `fr` | `fr-FR-DeniseNeural` | 6,076 |
| Spanish | `es` | `es-ES-ElviraNeural` | 6,076 |
| Italian | `it` | `it-IT-ElsaNeural` | 6,076 |
| Portuguese | `pt` | `pt-PT-DuarteNeural` | 6,076 |
| Japanese | `ja` | `ja-JP-NanamiNeural` | 6,076 |

## URL Layout

- **Word clip:** `https://spekachu.github.io/Wayword-Audio/audio/{lang}/w/{word_id}.mp3`
- **Example sentence clip:** `https://spekachu.github.io/Wayword-Audio/audio/{lang}/ex/{word_id}.mp3`

## Regenerating / Adding New Words

`generate_audio.py` is resumable and automatically skips existing non-empty `.mp3` files:

```bash
pip install edge-tts
python3 generate_audio.py --langs ja de en fr es it pt --concurrency 24
```

# Word-Wanderer-Audio

Static Neural TTS MP3 audio CDN for [Word Wanderer](https://spekachu.github.io/Word-Wanderer/), hosted via GitHub Pages.

## Contents

**36,092 MP3 clips** (2,578 words + 2,578 contextual example sentences × 7 languages):

| Language | Code | Neural Voice | Clips |
| :--- | :---: | :--- | ---: |
| English | `en` | `en-US-JennyNeural` | 5,156 |
| German | `de` | `de-DE-KatjaNeural` | 5,156 |
| French | `fr` | `fr-FR-DeniseNeural` | 5,156 |
| Spanish | `es` | `es-ES-ElviraNeural` | 5,156 |
| Italian | `it` | `it-IT-ElsaNeural` | 5,156 |
| Portuguese | `pt` | `pt-PT-DuarteNeural` | 5,156 |
| Japanese | `ja` | `ja-JP-NanamiNeural` | 5,156 |

## URL Layout

- **Word clip:** `https://spekachu.github.io/Word-Wanderer-Audio/audio/{lang}/w/{word_id}.mp3`
- **Example sentence clip:** `https://spekachu.github.io/Word-Wanderer-Audio/audio/{lang}/ex/{word_id}.mp3`

## Regenerating / Adding New Words

`generate_audio.py` is resumable and automatically skips existing non-empty `.mp3` files:

```bash
pip install edge-tts
python3 generate_audio.py --langs ja de en fr es it pt --concurrency 24
```

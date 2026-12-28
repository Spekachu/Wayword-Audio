#!/usr/bin/env python3
"""
Resumable async Neural TTS generator for Wayword using Microsoft Edge Neural voices.
Reads Wayword/client/src/data/words.json and writes:
  audio/{lang}/w/{word_id}.mp3   (word / expression)
  audio/{lang}/ex/{word_id}.mp3  (contextual example sentence)
"""
import argparse
import asyncio
import json
import os
import re
import sys
import time
import edge_tts

VOICES = {
    'ja': 'ja-JP-NanamiNeural',
    'de': 'de-DE-KatjaNeural',
    'en': 'en-US-JennyNeural',
    'fr': 'fr-FR-DeniseNeural',
    'es': 'es-ES-ElviraNeural',
    'it': 'it-IT-ElsaNeural',
    'pt': 'pt-PT-DuarteNeural',
}

PARENS_RE = re.compile(r'\s*\([^)]*\)')


def clean_spoken_text(text: str, lang: str, is_example: bool) -> str:
    t = (text or '').strip()
    if not t:
        return ''
    if not is_example and lang == 'en':
        # Strip disambiguation glosses like "tip (gratuity)" -> "tip"
        cleaned = PARENS_RE.sub('', t).strip()
        if cleaned:
            t = cleaned
        t = t.replace(' / ', ', ')
    return t


async def synth_one(
    sem: asyncio.Semaphore,
    voice: str,
    text: str,
    out_path: str,
    stats: dict,
):
    if os.path.exists(out_path) and os.path.getsize(out_path) > 200:
        stats['skipped'] += 1
        return

    tmp_path = out_path + '.tmp'
    async with sem:
        for attempt in range(1, 6):
            try:
                comm = edge_tts.Communicate(text=text, voice=voice)
                await asyncio.wait_for(comm.save(tmp_path), timeout=15)
                if os.path.exists(tmp_path) and os.path.getsize(tmp_path) > 200:
                    os.replace(tmp_path, out_path)
                    stats['done'] += 1
                    return
                raise RuntimeError('Empty audio output')
            except Exception as exc:
                if os.path.exists(tmp_path):
                    try:
                        os.remove(tmp_path)
                    except OSError:
                        pass
                if attempt == 5:
                    stats['failed'].append((out_path, str(exc)))
                    return
                await asyncio.sleep(0.6 * attempt)


async def generate_language(words: list, lang: str, out_root: str, concurrency: int):
    voice = VOICES[lang]
    w_dir = os.path.join(out_root, 'audio', lang, 'w')
    ex_dir = os.path.join(out_root, 'audio', lang, 'ex')
    os.makedirs(w_dir, exist_ok=True)
    os.makedirs(ex_dir, exist_ok=True)

    sem = asyncio.Semaphore(concurrency)
    stats = {'done': 0, 'skipped': 0, 'failed': []}
    tasks = []

    for w in words:
        wid = w['word_id']
        tr = next((t for t in w['words_translations'] if t['language_code'] == lang), None)
        if not tr:
            continue
        word_text = clean_spoken_text(tr.get('translation', ''), lang, False)
        ex_text = clean_spoken_text(tr.get('example', ''), lang, True)
        if word_text:
            tasks.append(
                synth_one(sem, voice, word_text, os.path.join(w_dir, f'{wid}.mp3'), stats)
            )
        if ex_text:
            tasks.append(
                synth_one(sem, voice, ex_text, os.path.join(ex_dir, f'{wid}.mp3'), stats)
            )

    total = len(tasks)
    t0 = time.time()
    print(f'[{lang}] Starting {total} clips with {voice} (concurrency={concurrency})...', flush=True)

    # Run in waves so progress logs nicely
    wave_size = 500
    for i in range(0, total, wave_size):
        wave = tasks[i : i + wave_size]
        await asyncio.gather(*wave)
        elapsed = time.time() - t0
        processed = stats['done'] + stats['skipped'] + len(stats['failed'])
        rate = stats['done'] / elapsed if elapsed > 0 and stats['done'] else 0
        print(
            f'[{lang}] {processed}/{total} (new={stats["done"]}, cached={stats["skipped"]}, '
            f'failed={len(stats["failed"])}, {rate:.1f} clips/s, {elapsed:.0f}s)',
            flush=True,
        )

    elapsed = time.time() - t0
    print(
        f'[{lang}] Finished in {elapsed:.1f}s: new={stats["done"]}, '
        f'cached={stats["skipped"]}, failed={len(stats["failed"])}',
        flush=True,
    )
    if stats['failed']:
        for path, err in stats['failed'][:10]:
            print(f'  FAIL {path}: {err}', flush=True)
    return len(stats['failed'])


async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        '--words',
        default='/home/antigravity/Spekachu/Wayword/client/src/data/words.json',
    )
    parser.add_argument(
        '--out',
        default='/home/antigravity/Spekachu/Wayword-Audio',
    )
    parser.add_argument(
        '--langs',
        nargs='+',
        default=['ja', 'de', 'en', 'fr', 'es', 'it', 'pt'],
    )
    parser.add_argument(
        '--ids',
        default=None,
        help='Comma-separated word_ids to process (e.g. --ids 169,170,3105)',
    )
    parser.add_argument(
        '--min-id',
        type=int,
        default=None,
        help='Only process words with word_id >= MIN_ID (e.g. --min-id 3231)',
    )
    parser.add_argument('--concurrency', type=int, default=24)
    args = parser.parse_args()

    with open(args.words, 'r', encoding='utf-8') as f:
        words = json.load(f)

    if args.ids:
        wanted = {int(tok.strip()) for tok in args.ids.split(',') if tok.strip()}
        words = [w for w in words if w.get('word_id') in wanted]
    if args.min_id is not None:
        words = [w for w in words if int(w.get('word_id', 0)) >= args.min_id]

    if not words:
        print('No matching words found for the given filter.', file=sys.stderr)
        sys.exit(1)

    total_failures = 0
    for lang in args.langs:
        if lang not in VOICES:
            print(f'Unknown language: {lang}', file=sys.stderr)
            continue
        total_failures += await generate_language(words, lang, args.out, args.concurrency)

    if total_failures:
        print(f'Completed with {total_failures} failed clips (re-run to retry).', file=sys.stderr)
        sys.exit(1)
    print('ALL REQUESTED LANGUAGES GENERATED WITH 0 FAILURES!')


if __name__ == '__main__':
    asyncio.run(main())

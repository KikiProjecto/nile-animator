#!/usr/bin/env python3
"""Generate/cache a natural-speed take from the owned pinned loopback Kokoro runtime."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time
import urllib.request
import wave
sys.dont_write_bytecode = True
from kokoro_setup import verify, sha
from captions import validate

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--runtime', type=Path, required=True)
    p.add_argument('--project', type=Path, required=True)
    p.add_argument('--input-file', type=Path, required=True)
    p.add_argument('--voice', default='af_heart')
    a = p.parse_args()
    try:
        identity = verify(a.runtime.expanduser().resolve())
        text = a.input_file.read_text().strip()
        if not text:
            raise ValueError('Empty narration')
        request_data = {'model': 'kokoro', 'input': text, 'voice': a.voice, 'speed': 1.0,
                        'response_format': 'wav', 'stream': False}
        fingerprint = {'request': request_data, 'engine_id': identity['engine_id'],
                       'adapter': 1, 'adapter_sha256': sha(Path(__file__).resolve())}
        key = hashlib.sha256(json.dumps(fingerprint, sort_keys=True).encode()).hexdigest()
        target = a.project.expanduser().resolve() / 'audio/kokoro' / key
        receipt = target / 'take.json'
        if receipt.is_file():
            record = json.loads(receipt.read_text())
            if (record['fingerprint'] != fingerprint or sha(target / 'take.wav') != record['wav_sha256']
                    or sha(target / 'response.json') != record['raw_metadata_sha256']
                    or sha(target / 'response.wav') != record['raw_response_sha256']):
                raise ValueError('Cached take differs; preserve it and inspect before reuse')
            raw_events = json.loads((target / 'response.json').read_text())['timestamps']
            expected_words = [{'text': x['word'], 'start': x['start_time'], 'end': x['end_time']}
                              for x in raw_events if any(c.isalnum() for c in x['word'])]
            with wave.open(str(target / 'take.wav'), 'rb') as cached_audio:
                measured_duration = cached_audio.getnframes() / cached_audio.getframerate()
            if record['words'] != expected_words or abs(record['duration'] - measured_duration) > 1e-9:
                raise ValueError('Cached timing no longer matches the measured take')
            validate(record['words'], measured_duration)
            print(json.dumps(dict(record, cache_hit=True, wav=str(target / 'take.wav')), indent=2)); return
        target.mkdir(parents=True, exist_ok=False)
        request = urllib.request.Request('http://127.0.0.1:8880/dev/captioned_speech',
                                         json.dumps(request_data).encode(), {'Content-Type': 'application/json'})
        started = time.monotonic()
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect)
        with opener.open(request, timeout=300) as response:
            response_data = json.load(response)
        raw = base64.b64decode(response_data['audio'], validate=True)
        (target / 'response.wav').write_bytes(raw)
        (target / 'response.json').write_text(json.dumps(response_data, indent=2) + '\n')
        with wave.open(str(target / 'response.wav'), 'rb') as incoming:
            if incoming.getcomptype() != 'NONE' or incoming.getsampwidth() != 2:
                raise ValueError('Expected uncompressed PCM16 WAV')
            channels, rate = incoming.getnchannels(), incoming.getframerate()
            pcm = incoming.readframes(incoming.getnframes())
        if not pcm or len(pcm) % (channels * 2):
            raise ValueError('Empty or partial PCM samples')
        with wave.open(str(target / 'take.wav'), 'wb') as outgoing:
            outgoing.setnchannels(channels); outgoing.setsampwidth(2); outgoing.setframerate(rate)
            outgoing.writeframes(pcm)
        subprocess.run(['ffmpeg', '-v', 'error', '-xerror', '-i', str(target / 'take.wav'), '-f', 'null', '-'], check=True, capture_output=True)
        duration = len(pcm) / (rate * channels * 2)
        words = [{'text': x['word'], 'start': x['start_time'], 'end': x['end_time']}
                 for x in response_data['timestamps'] if any(c.isalnum() for c in x['word'])]
        validate(words, duration)
        record = {'fingerprint': fingerprint, 'source_commit': identity['source_commit'],
                  'wav': str(target / 'take.wav'), 'wav_sha256': sha(target / 'take.wav'),
                  'raw_response_sha256': sha(target / 'response.wav'), 'pcm_sha256': hashlib.sha256(pcm).hexdigest(),
                  'raw_metadata_sha256': sha(target / 'response.json'),
                  'duration': duration, 'words': words, 'generation_seconds': time.monotonic() - started,
                  'timing_source': 'Kokoro model-derived spoken tokens; raw punctuation retained separately',
                  'speed': 1.0, 'human_listening': 'not performed', 'cache_hit': False,
                  'process_identity': 'Use owned kokoro_setup.py --serve route; process not independently attested'}
        with receipt.open('x') as f:
            json.dump(record, f, indent=2); f.write('\n')
        print(json.dumps(record, indent=2))
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as e:
        p.exit(2, f'Take failed; preserve raw files for inspection: {e}\n')

if __name__ == '__main__':
    main()

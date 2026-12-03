"""Build stock auditions through Nile's existing strict take adapter."""
import importlib.util
import json
from pathlib import Path
import shutil

BANK = Path(__file__).resolve().parent
ROOT = BANK.parents[1]
spec = importlib.util.spec_from_file_location('adapter', ROOT / 'scripts/kokoro_narration.py')
adapter = importlib.util.module_from_spec(spec)
spec.loader.exec_module(adapter)

def main():
    registry = json.loads((BANK / 'profiles.json').read_text())
    rows, failures = [], []
    for p in registry['profiles']:
        text = (BANK / p.get('audition_input', 'inputs/audition-en.txt')).read_text().strip()
        try:
            audio, data, duration, words, key, hit = adapter.get_take(BANK, text, p['voice'], p['speed'])
            target = BANK / 'samples' / (p['id'] + '.wav')
            if target.exists() and adapter.sha(target) != adapter.sha(audio):
                raise RuntimeError('Existing sample differs; preserve before replacing')
            if not target.exists():
                shutil.copyfile(audio, target)
            row = dict(profile=p['id'], voice=p['voice'], speed=p['speed'], language='en', text=text,
                       duration_seconds=duration, sample_rate=24000, channels=1,
                       sha256=adapter.sha(target), source=str(audio.relative_to(BANK)),
                       sample=str(target.relative_to(BANK)), request_sha256=key, cache_hit=hit,
                       timing_events=len(words), words=words, strict_decode='passed',
                       human_listening='unchecked', human_clone=False)
            (target.with_suffix('.json')).write_text(json.dumps(row, indent=2)+'\n')
            rows.append(row)
            print(json.dumps(dict(profile=p['id'], duration_seconds=duration, cache_hit=hit)), flush=True)
        except Exception as exc:
            failures.append(dict(profile=p['id'],voice=p['voice'],error=str(exc)))
            print(json.dumps(failures[-1]),flush=True)
        (BANK/'generation-receipts.json').write_text(json.dumps(dict(engine='Kokoro-FastAPI',language='en',
            human_cloning=False,listening='unchecked',samples=rows,failures=failures),indent=2)+'\n')
    if failures:
        raise SystemExit('Incomplete auditions; inspect failures')
    print('GENERATION_COMPLETE',len(rows),flush=True)

if __name__ == '__main__':
    main()

"""Verify auditions and create a listening montage and bounded delivery archive."""
import array
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import zipfile

BANK = Path(__file__).resolve().parent
ROOT = BANK.parents[1]

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def run(args):
    return subprocess.run(args, check=True, capture_output=True, text=True)

def write(p, data):
    p.write_text(json.dumps(data, ensure_ascii=False, indent=2)+'\n')

def main():
    registry = json.loads((BANK/'profiles.json').read_text())
    receipts = json.loads((BANK/'generation-receipts.json').read_text())
    assert len(registry['profiles']) == len(receipts['samples']) == 8
    assert not receipts.get('failures')
    checks, chunks, index = [], [], []
    silence = bytes(14400*2)  # 0.6 seconds at mono 24 kHz PCM16
    frame_count = 0
    for profile, row in zip(registry['profiles'],receipts['samples']):
        assert profile['id'] == row['profile']
        assert all(profile[key] == row[key] for key in ['voice','speed','language'])
        asset=ROOT/'tools/kokoro-fastapi/api/src/voices/v1_0'/(profile['voice']+'.pt')
        assert sha(asset)==profile['voice_asset_sha256']
        audio = BANK/row['sample']
        assert json.loads(audio.with_suffix('.json').read_text()) == row
        assert sha(audio) == row['sha256'] == sha(BANK/row['source'])
        run(['ffmpeg','-v','error','-xerror','-i',str(audio),'-f','null','-'])
        probe=json.loads(run(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(audio)]).stdout)
        stream=probe['streams'][0];duration=float(probe['format']['duration'])
        assert stream['channels']==1 and int(stream['sample_rate'])==24000
        assert abs(duration-row['duration_seconds'])<1/24000
        previous_start=previous_end=-1
        for word in row['words']:
            assert 0<=word['start']<=word['end']<=duration
            assert previous_start<=word['start'] and previous_end<=word['end']
            previous_start,previous_end=word['start'],word['end']
        raw=subprocess.check_output(['ffmpeg','-v','error','-i',str(audio),'-f','s16le','-ac','1','-ar','24000','-'])
        pcm=array.array('h');pcm.frombytes(raw)
        peak=max(abs(x) for x in pcm);rms=(sum(x*x for x in pcm)/len(pcm))**.5
        assert peak>100 and rms>10, 'Silent or near-silent audition'
        # Listening copy only; preserve original WAV. Uniform integrated-loudness target.
        normalized=subprocess.check_output(['ffmpeg','-v','error','-i',str(audio),'-af','loudnorm=I=-19:TP=-3:LRA=7','-f','s16le','-ac','1','-ar','24000','-'])
        start=frame_count/24000;frame_count+=len(normalized)//2
        index.append(dict(order=len(index)+1,profile=profile['id'],voice=profile['voice'],
                          start_seconds=start,end_seconds=frame_count/24000,
                          comparison_text=row['text'],human_listening='unchecked'))
        chunks.append(normalized)
        if len(index)<8:
            chunks.append(silence);frame_count+=len(silence)//2
        checks.append(dict(profile=profile['id'],sha256=sha(audio),duration_seconds=duration,
                           strict_full_decode=True,sample_rate=24000,channels=1,
                           word_timing_bounds=True,timing_events=len(row['words']),
                           non_silent=True,sample_peak_pcm16=peak,rms_pcm16=round(rms,3)))
    mp3=BANK/'audisi-8-suara.mp3'
    subprocess.run(['ffmpeg','-v','error','-y','-f','s16le','-ar','24000','-ac','1','-i','pipe:0',
                    '-c:a','libmp3lame','-b:a','128k',str(mp3)],input=b''.join(chunks),check=True)
    run(['ffmpeg','-v','error','-xerror','-i',str(mp3),'-f','null','-'])
    measure=run(['ffmpeg','-hide_banner','-i',str(mp3),'-af','loudnorm=I=-19:TP=-1:LRA=7:print_format=json','-f','null','-'])
    loudness,_=json.JSONDecoder().raw_decode(measure.stderr[measure.stderr.rfind('{'):])
    duration=float(run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(mp3)]).stdout)
    assert float(loudness['input_tp'])<=-1
    write(BANK/'audition-index.json',dict(time_basis='Decoded MP3 playback; encoder delay metadata handled by decoder',
          gap_seconds=.6,pcm_timeline_seconds=frame_count/24000,container_duration_seconds=duration,entries=index))
    cli=[sys.executable,str(BANK/'speak.py'),'--profile','narator_hangat','--language','en',
         '--project',str(BANK),'--input-file',str(BANK/'inputs/audition-en.txt')]
    cue=json.loads(run(cli).stdout)
    assert cue['cache_hit'] is True and cue['request_sha256']==receipts['samples'][0]['request_sha256']
    write(BANK/'evidence/cache-reuse.json',cue)
    test=run([sys.executable,'-m','unittest','discover','-s',str(BANK),'-p','test_speak.py','-v'])
    (BANK/'evidence/reuse-tests.txt').write_text(test.stdout+test.stderr)
    service=json.loads(run([sys.executable,str(ROOT/'tools/kokoro-runtime/service.py'),'status']).stdout)
    assert service['healthy']
    verification=dict(status='technical_checks_passed_listening_pending',sample_count=8,
        language='en',indonesian_vo_generated=False,human_clones=0,reference_tuner_activated=False,
        human_listening='unchecked',casting='provisional_until_listening',samples=checks,
        cache_reuse=dict(cache_hit=True,request_sha256=cue['request_sha256'],new_synthesis=False),
        reuse_tests=dict(passed=6),montage=dict(file=mp3.name,sha256=sha(mp3),
        container_duration_seconds=duration,pcm_timeline_seconds=frame_count/24000,
        integrated_lufs=float(loudness['input_i']),true_peak_dbtp=float(loudness['input_tp']),
        strict_full_decode=True,music_sfx='intentionally_absent_for_dry_audition'),
        excluded_candidates=[json.loads(p.read_text()) for p in sorted((BANK/'evidence').glob('rejected-*-timing.json'))],
        limitations=['English stock auditions only; not human voice cloning',
                     'Indonesian scripts unchanged; no Indonesian narration synthesized',
                     'No human listening or acting/pronunciation acceptance',
                     'Word timing is model-derived, not independent transcription',
                     'Reuse CLI requires existing Nile Kokoro installation at the documented folder'])
    write(BANK/'verification.json',verification)
    shutil.copyfile(ROOT/'tools/kokoro-fastapi/LICENSE',BANK/'LICENSE-Kokoro-FastAPI.txt')
    include=['README.md','profiles.json','casting-bmc.json','provenance.json','generation-receipts.json',
             'speak.py','test_speak.py','build_samples.py','finish_bank.py','audition-index.json','verification.json',
             'LICENSE-Kokoro-FastAPI.txt']
    include += [str(p.relative_to(BANK)) for p in sorted((BANK/'inputs').glob('*.txt'))]
    include += [str(p.relative_to(BANK)) for p in sorted((BANK/'samples').glob('*')) if p.suffix in ['.wav','.json']]
    archive=BANK/'nile-kokoro-bank-suara-v1.zip'
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
        for name in include:z.write(BANK/name,'kokoro-characters-v1/'+name)
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
        assert len([n for n in z.namelist() if n.endswith('.wav')])==8
        assert not any(n.endswith('.pt') or '/audio/' in n for n in z.namelist())
    print(json.dumps(dict(sample_count=8,montage=verification['montage'],archive_bytes=archive.stat().st_size)))

if __name__ == '__main__':main()

#!/usr/bin/env python3
"""Reproducible original CC0 music, synthetic SFX and typographic reaction clips."""
import array
import hashlib
import json
import math
from pathlib import Path
import random
import subprocess
import sys
import wave

ROOT = Path(__file__).resolve().parent
RATE = 24000


def tone(freq, t, wave_type='sine'):
    phase = 2 * math.pi * freq * t
    if wave_type == 'triangle':
        return 2 / math.pi * math.asin(math.sin(phase))
    return math.sin(phase)


def wav(name, kind, seconds, sample, tags):
    target = ROOT / 'assets' / kind / (name + '.wav')
    target.parent.mkdir(parents=True, exist_ok=True)
    if not target.exists():
        pcm = array.array('h', (round(max(-.85, min(.85, sample(i/RATE))) * 32767)
                                for i in range(round(seconds*RATE))))
        if sys.byteorder != 'little':
            pcm.byteswap()
        with wave.open(str(target), 'wb') as output:
            output.setparams((1, 2, RATE, len(pcm), 'NONE', 'not compressed'))
            output.writeframes(pcm.tobytes())
    return record(target, name, kind, tags, seconds)


def record(path, name, kind, tags, seconds):
    return {'id': name, 'kind': kind, 'path': str(path.relative_to(ROOT)), 'tags': tags,
            'duration': seconds, 'license': 'CC0-1.0', 'author': 'OpenBot original synthesis',
            'source': 'Local original; build_originals.py',
            'license_file': 'licenses/ORIGINALS-CC0.txt',
            'sha256': hashlib.sha256(path.read_bytes()).hexdigest()}


def main():
    assets = []
    for style, bpm, volume, timbre in [('lofi', 120, .12, 'sine'),
                                     ('ambient', 96, .09, 'sine'),
                                     ('upbeat', 128, .10, 'triangle'),
                                     ('playful', 120, .10, 'triangle')]:
        beat = 60/bpm
        seconds = 32*beat
        chords = [[130.81,164.81,196],[110,130.81,164.81],
                  [87.31,110,130.81],[98,123.47,146.83]]
        def music(t, style=style, beat=beat, seconds=seconds, timbre=timbre, volume=volume):
            chord = chords[int(t/(8*beat)) % 4]
            pulse = t % beat
            pad = sum(tone(f,t,timbre) + .25*tone(2*f,t) for f in chord)/3
            arp = chord[int(t/(beat/2)) % 3]*2
            melody = tone(arp,t,timbre)*math.exp(-8*(t%(beat/2)))
            kick = math.sin(2*math.pi*(50*pulse+3*(1-math.exp(-25*pulse))))*math.exp(-20*pulse)
            if style == 'ambient':
                result = .8*pad + .15*melody
            else:
                result = .5*pad + .35*melody + .7*kick
            # Continuous loop-safe edge envelope, no samples from existing recordings.
            return volume*result*min(1,t/.01,(seconds-t)/.01)
        assets.append(wav(f'original-music-{style}-loop', 'music', seconds, music,
                          [style, 'instrumental', 'loop', f'{bpm}bpm', 'background']))
    noise = random.Random(20261125)
    noise_table = [noise.uniform(-1,1) for _ in range(RATE*3)]
    def n(t):return noise_table[min(len(noise_table)-1,int(t*RATE))]
    sounds = [
        ('pop', .18, lambda t: .7*tone(800*math.exp(-12*t)+100,t)*math.exp(-30*t), ['ui','pop']),
        ('click', .08, lambda t: .5*n(t)*math.exp(-100*t), ['ui','click']),
        ('whoosh', .7, lambda t: .35*n(t)*math.sin(math.pi*t/.7)**2, ['transition','sweep']),
        ('riser', 1.4, lambda t: .22*tone(150+900*t,t)*(t/1.4), ['transition','rising']),
        ('downer', .9, lambda t: .25*tone(800*math.exp(-3*t),t)*math.exp(-3*t), ['transition','descending']),
        ('impact', .65, lambda t: (.55*tone(60,t)+.3*n(t))*math.exp(-12*t), ['impact','bass']),
        ('boing', .7, lambda t: .4*tone(180+120*math.cos(32*t)*math.exp(-4*t),t)*math.exp(-5*t), ['reaction','comic']),
        ('success', .8, lambda t: .3*tone([523.25,659.25,783.99][min(2,int(t/.25))],t)*math.exp(-5*(t%.25)), ['ui','positive']),
        ('error', .6, lambda t: .28*tone(220 if t<.3 else 164.81,t,'triangle')*min(1,(.6-t)*10), ['ui','negative']),
        ('sparkle', 1.1, lambda t: .22*tone([1046,1318,1568,2093][int(t/.15)%4],t)*math.exp(-3*t), ['magic','bright']),
        ('glitch', .5, lambda t: .24*n(t)*(int(t*40)%3!=0)*tone(80,t,'triangle'), ['transition','glitch']),
        ('coin', .35, lambda t: .25*tone(988 if t<.1 else 1319,t,'triangle')*math.exp(-5*t), ['retro','positive']),
        ('scratch', .65, lambda t: .18*n(t)*(1+tone(80+90*t,t))*math.exp(-2*t), ['reaction','scratch','synthetic']),
        ('dramatic-hit', 1.3, lambda t: sum(.17*tone(f,t) for f in [55,58.27,82.41])*math.exp(-3*t), ['reaction','dramatic','bass']),
        ('tiny-violin', 1.6, lambda t: .13*(tone(440*(1+.01*math.sin(35*t)),t,'triangle')+.3*tone(880,t))*min(1,t*8,(1.6-t)*4), ['reaction','sad','synthetic']),
        ('suspense', 2.0, lambda t: .1*(tone(220,t)+tone(233.08,t))*math.sin(math.pi*t/2), ['reaction','suspense']),
        ('countdown', 1.2, lambda t: .25*tone(660,t)*math.exp(-30*(t%.4)), ['ui','countdown']),
        ('notification', .6, lambda t: .25*(tone(880,t)+.4*tone(1320,t))*math.exp(-7*t), ['ui','notification']),
    ]
    for name,seconds,sample,tags in sounds:
        assets.append(wav('original-sfx-'+name,'sfx',seconds,sample,tags))
    font = '/usr/share/fonts/TTF/DejaVuSans-Bold.ttf'
    if not Path(font).exists():
        font = subprocess.check_output(['fc-match','-f','%{file}','DejaVu Sans:style=Bold'],text=True)
    memes = [('plot-twist','PLOT TWIST','THE BRIEF CHANGED AGAIN','dramatic-hit'),
             ('one-quick-edit','ONE QUICK EDIT','47 LAYERS LATER','boing'),
             ('loading','LOADING EXCUSE...','PLEASE HOLD','countdown'),
             ('wait-what','WAIT... WHAT?','REPLAY THAT','scratch'),
             ('tiny-win','SMALL WIN','WE TAKE THOSE','success'),
             ('deadline','DEADLINE: TODAY','CREATIVITY: BUFFERING','error')]
    for name,title,subtitle,sfx in memes:
        target = ROOT / 'assets/meme' / f'original-meme-{name}.mp4'
        target.parent.mkdir(parents=True,exist_ok=True)
        top = ROOT/'work'/f'{name}-top.txt'; bottom = ROOT/'work'/f'{name}-bottom.txt'
        top.parent.mkdir(exist_ok=True);top.write_text(title);bottom.write_text(subtitle)
        graph = (f'drawbox=x=30:y=430:w=660:h=360:color=0x20242b:t=fill,'
                 f'drawtext=fontfile={font}:textfile={top}:fontsize=42:fontcolor=white:'
                 "x=(w-tw)/2:y=500:enable='gte(t,0.1)',"
                 f'drawtext=fontfile={font}:textfile={bottom}:fontsize=26:fontcolor=0xffd166:'
                 "x=(w-tw)/2:y=660:enable='gte(t,0.7)'")
        if not target.exists():
            subprocess.run(['ffmpeg','-v','error','-n','-f','lavfi','-i',
                            'color=c=0x101318:s=720x1280:r=30:d=2',
                            '-i',str(ROOT/'assets/sfx'/f'original-sfx-{sfx}.wav'),
                            '-vf',graph,'-af','apad','-t','2','-c:v','libx264',
                            '-preset','fast','-crf','22','-pix_fmt','yuv420p','-c:a','aac',
                            '-movflags','+faststart',str(target)],check=True)
        assets.append(record(target,'original-meme-'+name,'meme',[name,'original','reaction','vertical'],2))
    transition_filters = {
        'white-flash': 'fade=t=out:st=0:d=0.6',
        'black-flash': 'fade=t=in:st=0:d=0.3,fade=t=out:st=0.3:d=0.3',
        'wipe': "geq=lum='if(lt(X,W*T/0.6),235,16)':cb=128:cr=128",
        'glitch': "noise=alls=90:allf=t+u,hue=s=0,eq=contrast=2",
    }
    for name,filters in transition_filters.items():
        target=ROOT/'assets/transitions'/f'original-transition-{name}.mp4'
        target.parent.mkdir(parents=True,exist_ok=True)
        if not target.exists():
            subprocess.run(['ffmpeg','-v','error','-n','-f','lavfi','-i',
                            'color=c=0xdddddd:s=720x1280:r=30:d=0.6',
                            '-i',str(ROOT/'assets/sfx/original-sfx-whoosh.wav'),
                            '-vf',filters,'-t','0.6','-c:v','libx264','-preset','fast',
                            '-crf','24','-pix_fmt','yuv420p','-c:a','aac',
                            '-movflags','+faststart',str(target)],check=True)
        assets.append(record(target,'original-transition-'+name,'transition',[name,'stinger','full-screen'],.6))
    license_dir=ROOT/'licenses';license_dir.mkdir(exist_ok=True)
    (license_dir/'ORIGINALS-CC0.txt').write_text(
        'Original music synthesis, SFX synthesis, typographic reaction cards and transition clips.\n'
        'Created locally for this library; no third-party audio/video samples.\n'
        'To the extent copyright applies, these original assets are dedicated under CC0 1.0 Universal.\n'
        'https://creativecommons.org/publicdomain/zero/1.0/\n'
        'Font: DejaVu Sans (separate font license; font file not redistributed).\n'
        'Generated music uses a loop-safe edge fade; test the seam for the chosen use.\n')
    (ROOT/'originals.json').write_text(json.dumps(assets,indent=2)+'\n')
    print(json.dumps({'original_assets':len(assets),'music':4,'sfx':len(sounds),
                      'meme':len(memes),'transition':len(transition_filters)}))


if __name__=='__main__':main()

"""Procedural stereo score and needle Foley for the Paper Vinyl example."""
from array import array
from math import exp, pi, sin, sqrt, tau
from random import Random
import sys
import wave

RATE = 48000
LENGTH = 24
CUES = (1.25, 12.548)
TRACK_LENGTH = 9.856


def write_score(path, music=True):
    """Synthesize the bundled score and physical cue sounds. No samples are used."""
    left = array("f", [0.0]) * (RATE * LENGTH)
    right = array("f", [0.0]) * (RATE * LENGTH)
    rng = Random(74)

    def place(at, span, pan, voice):
        start = round(at * RATE)
        for index in range(max(0, -start), min(round(span * RATE), len(left) - start)):
            x = index / RATE
            sample = voice(x) * min(1., x / .003, max(0., (span - x) / .019))
            left[start+index] += sample * sqrt((1-pan)/2)
            right[start+index] += sample * sqrt((1+pan)/2)

    def note(at, length, midi, volume, pan, color):
        hz = 440 * 2 ** ((midi - 69) / 12)
        place(at, length, pan, lambda t: volume * exp(-t/(.11 + length*.14))
              * (sin(tau*hz*t) + color*.37*sin(tau*2*hz*t) + color*.16*sin(tau*3*hz*t)))

    def click(at, volume, pan, hz=420, tail=.015):
        place(at, tail*6, pan, lambda t: volume * exp(-t/tail)
              * (.62*sin(tau*hz*t) + .22*sin(tau*hz*2.51*t) + .16*rng.uniform(-1,1)))

    def brush(at, length, pan, volume):
        low = 0.
        def voice(t):
            nonlocal low
            low += .12 * (rng.uniform(-1,1) - low)
            return volume * low * sin(pi*t/length)**2 * (.8+.2*sin(73*t))
        place(at,length,pan,voice)

    if music:
        # The phrases share the mechanical tempo. Side A uses syncopated muted
        # chords. Side B answers with a higher, more open mallet motif.
        beat = TRACK_LENGTH / 16
        chords = (((45,57,60,64,67),(41,57,60,64,67),(43,55,59,62,65),(40,56,59,62,67)),
                  ((43,55,59,62,69),(40,55,59,62,66),(48,55,60,64,67),(38,54,57,60,64)))
        motifs = ((72,67,74,71,76,69,65,67), (79,74,81,76,78,83,81,74))
        for side, cue in enumerate(CUES):
            for index in range(16):
                t = cue + index * beat
                root,*mid = chords[side][index//4]
                place(t,.28,.02,lambda x: .29*exp(-19*x)*sin(tau*(45*x+.29*(1-exp(-66*x)))))
                if index % 2:
                    place(t,.10,-.17,lambda x: .17*exp(-49*x)*(.76*rng.uniform(-1,1)+.24*sin(tau*168*x)))
                for offset, amplitude in ((0,.076),(.5,.106),(.76,.053 if index%2 else .013)):
                    at=t+beat*offset
                    place(at,.064,.34,lambda x,g=amplitude: g*exp(-72*x)*rng.uniform(-1,1))
                note(t+.017,.29,root,.173,-.03,.72)
                if index % 4 in (0,2):
                    note(t+.70*beat,.16,root+(12 if side else 7),.114,.06,.81)
                for pitch_index,pitch in enumerate(mid):
                    note(t+beat*(.29 if not side else .49)+.008*pitch_index,.21,pitch,.061,
                         -.45+.25*pitch_index,.92 if not side else .46)
                if index%2==0 or side:
                    note(t+beat*.54,.26,motifs[side][index%8],.108,.22,.42 if side else .63)
                if side and index%4==3:
                    note(t+beat*.78,.16,motifs[side][(index+1)%8]+12,.052,.42,.36)
            cut=round((cue+TRACK_LENGTH)*RATE)
            for index in range(cut-round(.065*RATE), min(len(left),cut+round(.3*RATE))):
                gain=max(0., min(1.,(cut-index)/(.065*RATE)))
                left[index]*=gain
                right[index]*=gain

    for at,vol,pan,hz in ((.22,.12,.38,225),(1.25,.21,.26,432),(3.408,.075,-.17,262),
                         (4.122,.18,-.30,173),(11.105,.13,.28,381),(12.548,.21,.24,459),
                         (22.405,.13,.28,345),(23.55,.11,.39,204)):
        click(at,vol,pan,hz)
    for at,length,pan,gain in ((1.32,.31,.10,.05),(4.19,.43,-.28,.09),(11.18,.72,-.03,.08),
                               (12.63,.42,.12,.06),(20.60,.78,-.30,.21),(22.45,.80,.03,.10)):
        brush(at,length,pan,gain)
    for at, gain in ((8.60,.091),(8.77,.065)):
        place(at,.55,-.11, lambda x,g=gain: g*(sin(tau*915*x)*exp(-7*x)+.31*sin(tau*2237*x)*exp(-13*x)))

    peak=max(max(map(abs,left)),max(map(abs,right)),.91)
    scale=.91/peak * 32767
    mixed=array("h",(round(s*scale) for pair in zip(left,right) for s in pair))
    if sys.byteorder=="big":
        mixed.byteswap()
    with wave.open(str(path),"wb") as handle:
        handle.setparams((2,2,RATE,0,"NONE","not compressed"))
        handle.writeframes(mixed.tobytes())

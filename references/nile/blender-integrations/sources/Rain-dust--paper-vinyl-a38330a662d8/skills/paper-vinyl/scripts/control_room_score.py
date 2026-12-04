"""Synthesize the Control Room demo's stereo bed and needle Foley."""

from array import array
from math import exp, sin, sqrt, tau
from random import Random
import sys
import wave

from control_room_cues import BEAT, LAND_AT, LENGTH, LIFT_AT, cue_times
from score import RATE


def write_control_room_score(path, config):
    kicks, replies = cue_times(config)
    frames = round(LENGTH*RATE)
    left, right = array("f", [0.])*frames, array("f", [0.])*frames
    random = Random(109)

    def place(at, duration, gain, pan, voice):
        start = round(at*RATE)
        length = min(round(duration*RATE), frames-start)
        l_gain, r_gain = gain*sqrt((1-pan)/2), gain*sqrt((1+pan)/2)
        for i in range(max(0,-start), length):
            t = i/RATE
            value = voice(t)*min(1., t/.003, (length-i)/(.016*RATE))
            left[start+i] += l_gain*value
            right[start+i] += r_gain*value

    def click(t):
        return exp(-126*t)*(.45*sin(tau*630*t)+.55*random.uniform(-1,1))

    place(LAND_AT,.12,.24,.37,click)
    roots = (36,36,39,43,36,36,34,39)
    for i, (kick, reply) in enumerate(zip(kicks, replies)):
        place(kick,.31,.54,0.,lambda t:exp(-17*t)*sin(tau*(44*t+.37*(1-exp(-77*t)))))
        if i%2==1:
            place(reply,.135,.23,-.17,lambda t:exp(-34*t)*
                  (.67*random.uniform(-1,1)+.33*sin(tau*173*t)))
        for at, strength in ((kick+.031, .075), (reply, .112), (reply+.19*BEAT, .048)):
            place(at,.057,strength,.28,lambda t:exp(-79*t)*random.uniform(-1,1))

        f = 440*2**((roots[i%8]-69)/12)
        place(kick+.062,.29,.29,0.,lambda t:
              exp(-9*t)*(sin(tau*f*t)+.22*sin(tau*2*f*t)+.08*sin(tau*4*f*t)))
        if i%4 in (0,1,3):
            accent = roots[i%8]+(19 if i%4==3 else 24)
            hz = 440*2**((accent-69)/12)
            place(reply+.035,.24,.16,-.40 if i%4==0 else .30,
                  lambda t:exp(-15*t)*sin(tau*hz*t+.59*exp(-18*t)*sin(tau*hz*2.01*t)))
        if i in (9,17,25):
            place(kick+.027,.31,.115,.10,lambda t:
                  exp(-12*t)*sin(tau*(180*t+86*t*t))*(.57+.43*sin(82*t)))

    fade = .082
    for i in range(round((LIFT_AT-fade)*RATE), frames):
        gain = max(0.,(LIFT_AT-i/RATE)/fade)
        left[i] *= gain
        right[i] *= gain
    place(LIFT_AT+.024,.12,.24,.37,click)

    scale = .91/max(.91, max(map(abs,left)), max(map(abs,right)))*32767
    pcm = array("h",(round(sample*scale) for pair in zip(left,right) for sample in pair))
    if sys.byteorder == "big":
        pcm.byteswap()
    with wave.open(str(path),"wb") as target:
        target.setparams((2,2,RATE,0,"NONE","not compressed"))
        target.writeframes(pcm.tobytes())

"""Timebase shared by the Control Room scene and its original score."""

from bisect import bisect_right
from math import exp, isfinite

FPS = 24
LENGTH = 24.5
LAND_AT = 1.107
BEAT = 60 / 89
BEATS = 32
LIFT_AT = LAND_AT + BEATS * BEAT

KICK_OFFSETS = [0.01,-0.035,0.01,0.06,0.01,-0.05,-0.045,0.065,0.01,-0.055,0.01,-0.05,0.02,-0.045,0.02,0.01,-0.045,-0.04,-0.005,0.065,0.01,-0.05,0.015,-0.05,0.01,-0.05,0.01,0.06,0.01,-0.04,0.03,0.01]
REPLY_POSITIONS = [0.418417,1.403583,2.425833,3.403583,4.403583,5.403583,6.670583,7.403583,8.663167,9.411,10.670583,11.403583,12.663167,13.396167,14.670583,15.403583,16.65575,17.403583,18.670583,19.403583,20.670583,21.403583,22.670583,23.403583,24.65575,25.418417,26.670583,27.411,28.403583,29.396167,30.663167,31.403583]


def cue_times(config):
    """Return the kick and response marks in seconds from film start."""
    if "onsets" not in config:
        return ([round(LAND_AT+i*BEAT+offset, 5) for i,offset in enumerate(KICK_OFFSETS)],
                [round(LAND_AT+position*BEAT, 5) for position in REPLY_POSITIONS])
    marks = config["onsets"]
    if not isinstance(marks, dict) or set(marks) != {"kick", "reply"}:
        raise ValueError("onsets must contain kick and reply lists in film seconds.")
    kicks, replies = marks["kick"], marks["reply"]
    for name, values in (("kick", kicks), ("reply", replies)):
        if (not isinstance(values, list) or len(values) != BEATS
                or any(type(t) not in (int, float) or not isfinite(t) for t in values)):
            raise ValueError(f"onsets.{name} must contain {BEATS} finite times.")
    for i, (kick, reply) in enumerate(zip(kicks, replies)):
        nominal = LAND_AT+i*BEAT
        if not max(0, nominal-.28*BEAT) <= kick <= nominal+.28*BEAT:
            raise ValueError(f"Kick {i+1} is outside its beat slot. Retime the scene for a different tempo.")
        if not kick < reply < (kicks[i+1] if i+1<BEATS else LIFT_AT):
            raise ValueError(f"Reply {i+1} must follow its kick and precede the next kick or needle lift.")
    return kicks, replies


def meter_levels(t, kicks, replies):
    """Return the demo's left and right meter envelopes."""
    if not LAND_AT <= t < LIFT_AT:
        return 0., 0.

    def pulse(times, decay):
        i = bisect_right(times, t)-1
        return exp(-(t-times[i])*decay) if i >= 0 else 0.

    bass, top = pulse(kicks, 10.), pulse(replies, 15.)
    return .36+.46*bass+.14*top, .37+.29*bass+.24*top

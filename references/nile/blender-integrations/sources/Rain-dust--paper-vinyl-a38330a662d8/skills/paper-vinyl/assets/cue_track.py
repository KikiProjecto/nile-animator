"""Convert measured, excerpt-relative seconds to single, repeatable contact frames."""
from bisect import bisect_right
from math import isfinite
class CueTrack:
    def __init__(self,seconds,fps):
        if not isfinite(fps) or fps<=0:raise ValueError('A positive frame rate is required.')
        times=list(seconds)
        if any(not isfinite(t) or t<0 for t in times):raise ValueError('Invalid cue time.')
        self.fps=fps
        self.frames=tuple(sorted({1+int(t*fps+.5) for t in times}))
    def age(self,frame):
        i=bisect_right(self.frames,frame)-1
        return (frame-self.frames[i])/self.fps if i>=0 else float('inf')


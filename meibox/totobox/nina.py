"""Nina's secret: hold L1+R1 for 10 s on the home screen and Nina (the user's calico cat) comes
to take care of Mei; hold again and she says goodbye. Whether she is there is kept in settings["nina"].

Her face is assets/meibox/nina.png, cut from arte/nina.jpg in tools/nina_studio.html.
"""
HOLD_S = 10       # how long L1+R1 must be held
HELLO_S = 8       # how long her "Oi, Mei" balloon stays up
BYE_S = 4         # she stays this long saying goodbye, then leaves


class ShoulderHold:
    """Fires once when both shoulders have been held for HOLD_S; letting go re-arms it."""

    def __init__(self, hold_s=HOLD_S):
        self.hold_s = hold_s
        self.since = None
        self.armed = True

    def update(self, both_down, now):
        if not both_down:
            self.since, self.armed = None, True
            return False
        if not self.armed:
            return False
        if self.since is None:
            self.since = now
        if now - self.since >= self.hold_s:
            self.since, self.armed = None, False
            return True
        return False

    def next_wake(self):
        return self.since + self.hold_s if self.since is not None else None


class NinaState:
    """What the home screen shows: her face, and a balloon for a few seconds after she arrives or leaves."""

    def __init__(self, here=False):
        self.here = here
        self.line = None      # (text, until)

    def toggle(self, now, hello, bye):
        self.here = not self.here
        self.line = (hello, now + HELLO_S) if self.here else (bye, now + BYE_S)
        return self.here

    def speech(self, now):
        if self.line and now < self.line[1]:
            return self.line[0]
        return None

    def visible(self, now):
        """She stays on screen while saying goodbye."""
        return self.here or self.speech(now) is not None

    def next_wake(self, now):
        return self.line[1] if self.line and now < self.line[1] else None

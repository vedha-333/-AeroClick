"""Camera-independent interaction rules for the AeroClick stage."""
from math import dist

TARGETS = ((395, 260), (650, 165), (170, 370), (210, 135), (605, 380), (400, 195))
RADIUS = 48


class Challenge:
    def __init__(self):
        self.hits = 0
        self.misses = 0
        self.start = self.finish = self.entered = None

    @property
    def accuracy(self):
        attempts = self.hits + self.misses
        return self.hits / attempts if attempts else 0

    @property
    def target(self):
        return TARGETS[self.hits] if self.hits < len(TARGETS) else None

    def elapsed(self, now):
        if self.start is None:
            return 0.0
        return (self.finish if self.finish is not None else now) - self.start

    def update(self, point, now):
        """Hold the first target to start. Break contact to cancel a partial hold."""
        if point is None or self.target is None or dist(point, self.target) > RADIUS:
            if self.entered is not None:
                self.misses += 1
            self.entered = None
            return 0.0
        if self.entered is None:
            self.entered = now
        progress = (now - self.entered) / 0.45
        if progress >= 1:
            if self.start is None:
                self.start = now
            self.hits += 1
            self.entered = None
            if self.target is None:
                self.finish = now
            return 0.0
        return progress

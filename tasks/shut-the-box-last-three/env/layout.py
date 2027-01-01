from random import Random

OPEN, BANK, FELT = 0.375, 0.565, 0.026
KEY = (0.47, 0.0)
STEP = 0.002
LIMIT = 120


def lane(n):
    return (n - 5) * 0.056


def start(seed):
    r = Random(170011 + seed)
    # Small placement errors relative to a fixed jig. The controller aims at nominal centres.
    return [
        (
            round(OPEN + r.uniform(-0.0015, 0.0015), 6),
            round(lane(n) + r.uniform(-0.0025, 0.0025), 6),
            round(r.uniform(-0.035, 0.035), 6),
        )
        for n in range(1, 10)
    ]

"""Detectors sample the plant at 100 Hz. A tool request by itself never scores."""

from env.layout import BANK, FELT, lane


class Dwell:
    def __init__(self, frames):
        self.frames = frames
        self.count = 0

    def update(self, state):
        self.count = self.count + 1 if state else 0
        return self.count >= self.frames


def inside(n, xyz, upright):
    x, y, z = xyz
    return (
        abs(x - BANK) < 0.012
        and abs(y - lane(n)) < 0.008
        and abs(z - FELT - 0.016) < 0.001
        and upright > 0.98
    )


class Sensors:
    def __init__(self, m, d):
        self.d = d
        self.ids = m.geom_bodyid
        self.left, self.right = (m.body(k).id for k in ("left_finger", "right_finger"))
        self.cap = m.body("key").id
        self.floor = m.geom("surface").id
        self.items = {n: d.body("tile" + str(n)) for n in range(1, 10)}
        self.reset()

    def reset(self, n=None):
        self.n = n
        self.lift = Dwell(5)
        self.press = Dwell(3)
        self.rest = Dwell(12)
        self.grasped = self.pressed = False
        self.held = 0

    def update(self):
        d = self.d
        geoms = d.contact.geom
        bodies = self.ids[geoms]
        b = self.items[self.n].id if self.n else self.cap
        which = (bodies == b).any(axis=1)
        other = bodies[which]
        left = self.left in other
        right = self.right in other
        if self.n is None:
            if self.press.update(d.joint("spring").qpos[0] > 0.005 and (left or right)):
                self.pressed = True
            return
        item = self.items[self.n]
        supported = self.floor in geoms[which]
        self.held = self.n if left and right and not supported else 0
        if self.lift.update(self.held and item.xpos[2] > FELT + 0.05):
            self.grasped = True
        self.rest.update(
            supported
            and not (left or right)
            and inside(self.n, item.xpos, item.xmat[8])
            and max(abs(item.cvel[:3])) < 0.15
            and max(abs(item.cvel[3:])) < 0.012
        )

    def stable(self, nums):
        return all(inside(n, self.items[n].xpos, self.items[n].xmat[8]) for n in nums)

"""Damped least squares on a scratch state. Only actuator targets go to the plant."""

import numpy as np
import mujoco as mj
from functools import lru_cache
from env.layout import FELT, OPEN, BANK, KEY, lane

HOME = np.array([0.0, -0.3, 0.0, -2.0, 0.0, 1.7, -np.pi / 4])
ROT = np.array([[0.0, 1.0, 0.0], [1.0, 0.0, 0.0], [0.0, 0.0, -1.0]])
HIGH = 0.152
READY = (0.47, 0.0, HIGH)
PARK = (0.47, -0.292, HIGH)


@lru_cache(maxsize=256)
def ik(m, xyz):
    d = mj.MjData(m)
    q = d.qpos[:7]
    q[:] = HOME
    jac = np.zeros((6, m.nv))
    target = np.array(xyz) + [0, 0, 0.103]
    h = d.body("hand")
    for _ in range(60):
        mj.mj_kinematics(m, d)
        mj.mj_comPos(m, d)
        delta = ROT @ h.xmat.reshape(3, 3).T
        err = np.r_[
            target - h.xpos,
            0.5
            * np.array(
                [
                    delta[2, 1] - delta[1, 2],
                    delta[0, 2] - delta[2, 0],
                    delta[1, 0] - delta[0, 1],
                ]
            ),
        ]
        if np.linalg.norm(err) < 1e-6:
            return q.copy()
        mj.mj_jacBody(m, d, jac[:3], jac[3:], h.id)
        j = jac[:, :7]
        q += np.clip(j.T @ np.linalg.solve(j @ j.T + 1e-5 * np.eye(6), err), -0.2, 0.2)
        np.clip(q, m.jnt_range[:7, 0] + 0.01, m.jnt_range[:7, 1] - 0.01, out=q)
    raise ValueError((xyz, q, err))


class Motor:
    def __init__(self, m, d, advance):
        self.m, self.d, self.advance = m, d, advance
        self.q = ik(m, PARK)
        self.grip = 255.0
        self.k = m.actuator_gainprm[:7, 0]
        self.kd = -m.actuator_biasprm[:7, 2]

    def move(self, label, xyz=None, grip=None, duration=0.32, settle=0.08):
        dest = self.q if xyz is None else ik(self.m, tuple(xyz))
        delta = dest - self.q
        secs = max(duration, np.max(np.abs(delta)) * 1.03)
        if grip is not None and grip != self.grip:
            secs = max(secs, 1.0)
        steps = int(np.ceil(secs / 0.01))
        end = self.grip if grip is None else grip
        for i in range(1, steps + int(round(settle / 0.01)) + 1):
            u = min(i / steps, 1.0)
            a = u * u * u * (10 + u * (-15 + 6 * u))
            dq = delta * (30 * u * u * (1 - u) ** 2 / (0.01 * steps))
            self.d.ctrl[:7] = (
                self.q + delta * a + (self.d.qfrc_bias[:7] + self.kd * dq) / self.k
            )
            self.d.ctrl[7] = self.grip + (end - self.grip) * a
            self.advance(label, 5)
        self.q, self.grip = dest, end

    def press(self):
        self.move("approach", READY, 0, 0.45)
        self.move("press", (*KEY, FELT + 0.023), duration=0.47, settle=0.14)
        self.move("retract", READY, 255, 0.48)
        self.move("survey", PARK, duration=0.64, settle=0.20)

    def transfer(self, n):
        y = lane(n)
        self.move("reach", (OPEN, y, HIGH), 255, 0.46)
        self.move("lower", (OPEN, y, FELT + 0.017), duration=0.48)
        self.move("grasp", grip=0, duration=0.23, settle=0.13)
        self.move("lift", (OPEN, y, HIGH), duration=0.50)
        self.move("carry", (BANK, y, HIGH), duration=0.65)
        self.move("place", (BANK, y, FELT + 0.019), duration=0.52)
        self.move("release", grip=255, duration=0.22, settle=0.16)
        self.move("clear", (BANK, y, HIGH), duration=0.48)

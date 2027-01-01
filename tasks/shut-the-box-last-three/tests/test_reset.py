import unittest
from pathlib import Path
from importlib.util import find_spec
from env.trial import describe


class Layout(unittest.TestCase):
    def test_reset(self):
        self.assertEqual(describe(31), describe(31))
        self.assertNotEqual(describe(31), describe(21))
        for i in range(160):
            self.assertFalse(describe(i)["problems"])


@unittest.skipUnless(
    find_spec("mujoco")
    and (
        Path(__file__).resolve().parents[1] / "downloads/franka_emika_panda/panda.xml"
    ).exists(),
    "install the simulator and Panda to run dynamics",
)
class Physical(unittest.TestCase):
    def test_physical_reset(self):
        from env.scene import model
        from env.trial import reset

        m = model()
        a, b = reset(m, 31), reset(m, 31)
        self.assertTrue((a.qpos == b.qpos).all())
        self.assertTrue((b.qvel == 0).all())

    def test_roll_and_transfer(self):
        from env.trial import run
        from tempfile import TemporaryDirectory

        def policy(obs):
            return ("press",) if obs["total"] is None else ("bank", 9)

        with TemporaryDirectory() as tmp:
            r = run(policy, 7, faces=[(4, 5)], archive=Path(tmp) / "smoke.npz")
            self.assertEqual(r["source_score"], 36)
            self.assertEqual(
                [e["event"] for e in r["events"] if e["event"] != "tool"],
                ["press", "roll", "lift", "placed", "close", "rolls_exhausted"],
            )

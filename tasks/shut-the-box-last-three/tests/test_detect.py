import unittest
from env.detect import Dwell, inside
from env.layout import BANK, FELT


class Detector(unittest.TestCase):
    def test_dwell_breaks(self):
        x = Dwell(3)
        self.assertEqual(
            [x.update(i) for i in [1, 1, 0, 1, 1, 1, 0]],
            [False, False, False, False, False, True, False],
        )

    def test_lane(self):
        pose = [BANK, 0.0, FELT + 0.016]
        self.assertTrue(inside(5, pose, 1.0))
        self.assertFalse(inside(6, pose, 1.0))
        self.assertFalse(inside(5, pose, -1.0))
        self.assertFalse(inside(5, [BANK, 0.0, FELT + 0.03], 1.0))

    def test_nominal_bank_is_not_a_lift(self):
        from env.detect import Sensors

        # No grasp witness on reset, even after a long dwell.
        s = Sensors.__new__(Sensors)
        s.reset(5)
        for _ in range(13):
            s.rest.update(True)
        self.assertFalse(s.grasped)

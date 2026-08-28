import unittest

from qwen3_korean_guard.emotion.planner import EmotionPlanner
from qwen3_korean_guard.models import EmotionPlan


class EmotionTests(unittest.TestCase):
    def test_clamp_anger(self):
        planner = EmotionPlanner(automatic_max=0.70)
        p = planner.clamp(EmotionPlan(primary="anger", intensity=0.98, control=1.2, shout=True))
        self.assertEqual(p.intensity, 0.70)
        self.assertEqual(p.control, 1.0)

    def test_scene_transition_guard(self):
        planner = EmotionPlanner(max_scene_delta=0.18)
        previous = EmotionPlan(primary="anger", intensity=0.30)
        current = EmotionPlan(primary="anger", intensity=0.70)
        guarded = planner.guard_transition(previous, current)
        self.assertAlmostEqual(guarded.intensity, 0.48)


if __name__ == "__main__":
    unittest.main()

import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from totobox import theme as T  # noqa: E402
from totobox.nina import BYE_S, HELLO_S, HOLD_S, NinaState, ShoulderHold  # noqa: E402


class ShoulderHoldTest(unittest.TestCase):
    def test_fires_after_ten_seconds_held(self):
        h = ShoulderHold()
        self.assertFalse(h.update(True, 100.0))
        self.assertEqual(h.next_wake(), 100.0 + HOLD_S)
        self.assertFalse(h.update(True, 109.9))
        self.assertTrue(h.update(True, 110.0))

    def test_fires_once_until_released(self):
        h = ShoulderHold()
        h.update(True, 0)
        self.assertTrue(h.update(True, HOLD_S))
        self.assertFalse(h.update(True, HOLD_S * 3))
        self.assertIsNone(h.next_wake())
        h.update(False, HOLD_S * 3)
        h.update(True, 100)
        self.assertTrue(h.update(True, 100 + HOLD_S))

    def test_letting_go_starts_over(self):
        h = ShoulderHold()
        h.update(True, 0)
        h.update(False, 9)
        self.assertFalse(h.update(True, 10))
        self.assertFalse(h.update(True, 19))
        self.assertTrue(h.update(True, 20))


class NinaStateTest(unittest.TestCase):
    def test_arrives_with_hello_then_stays_quiet(self):
        n = NinaState(False)
        self.assertFalse(n.visible(0))
        self.assertTrue(n.toggle(0, "oi", "tchau"))
        self.assertEqual(n.speech(1), "oi")
        self.assertEqual(n.next_wake(1), HELLO_S)
        self.assertIsNone(n.speech(HELLO_S))
        self.assertTrue(n.visible(HELLO_S + 100))

    def test_says_goodbye_then_leaves(self):
        n = NinaState(True)
        self.assertFalse(n.toggle(50, "oi", "tchau"))
        self.assertEqual(n.speech(51), "tchau")
        self.assertTrue(n.visible(51))
        self.assertFalse(n.visible(50 + BYE_S))

    def test_saved_state_comes_back_without_balloon(self):
        n = NinaState(True)
        self.assertTrue(n.visible(0))
        self.assertIsNone(n.speech(0))


class AssetTest(unittest.TestCase):
    def test_face_is_a_small_png(self):
        with open(T.NINA, "rb") as f:
            self.assertEqual(f.read(8), b"\x89PNG\r\n\x1a\n")
        self.assertLess(os.path.getsize(T.NINA), 200 * 1024)


if __name__ == "__main__":
    unittest.main()

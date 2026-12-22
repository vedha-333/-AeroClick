"""Offline gesture and dashboard regression checks. No hardware input."""
import unittest
from contextlib import ExitStack
from types import SimpleNamespace
from unittest.mock import Mock, patch

import numpy as np
from laptop import Panel, tile_at
from challenge import Challenge


class LaptopTests(unittest.TestCase):
    def test_dwell(self):
        p = Panel()
        for t in [0, .5, 1.2, 2.7]:
            p.update(True, None, t)
        self.assertTrue(p.active)
        point = (110, 110)
        self.assertIsNone(p.update(False, point, 3))
        self.assertEqual(p.update(False, point, 4), 0)
        self.assertIsNone(p.update(False, point, 5))
        p.update(False, None, 6)
        self.assertIsNone(p.update(False, point, 7))
        p.update(False, None, 7.1)
        self.assertIsNone(p.update(False, point, 8))
        self.assertIsNone(tile_at((230, 130)))

    def test_actions(self):
        p, keys = Panel(), Mock()
        keys.getActiveWindow.return_value.title = "Document"
        for index in (0, 1, 2, 5, 6, 7):
            p.execute(index, keys)
        self.assertEqual([c.args[0] for c in keys.press.call_args_list],
                         ["volumedown", "volumeup", "playpause"])
        keys.hotkey.assert_called_once_with("alt", "tab")
        keys.getActiveWindow.return_value.minimize.assert_called_once()
        self.assertFalse(p.scroll)
        with patch("laptop.subprocess.Popen") as start:
            p.execute(4, keys)
            self.assertIn("CurrentBrightness + (10)", start.call_args.args[0][-1])

    def test_hold_accuracy(self):
        game = Challenge()
        game.update(game.target, 0)
        game.update(None, .2)
        game.update(None, .3)
        game.update(game.target, 1)
        game.update(game.target, 2)
        self.assertEqual(game.accuracy, .5)

    def test_camera_loop(self):
        import main
        with ExitStack() as stack:
            mock = lambda obj, key: stack.enter_context(patch.object(obj, key))
            keys = mock(main, "pyautogui")
            keys.size.return_value = (1920, 1080)
            cv = main.cv2
            for method in ("namedWindow", "resizeWindow", "moveWindow", "imshow",
                           "destroyAllWindows", "setWindowProperty", "getWindowImageRect"):
                mock(cv, method)
            mock(cv, "getWindowProperty").return_value = 1
            mock(cv, "waitKey").side_effect = [ord("m"), -1, ord("m"), 27]
            cam = mock(cv, "VideoCapture").return_value
            cam.read.return_value = True, np.zeros((480, 640, 3), np.uint8)
            hand = SimpleNamespace(landmark=[SimpleNamespace(x=.4, y=.4)] * 21)
            hands = mock(main.mp.solutions.hands, "Hands").return_value
            hands.process.return_value.multi_hand_landmarks = [hand]
            mock(main.mp.solutions.drawing_utils, "draw_landmarks")
            mock(main, "detect_gesture").return_value = "POINT"
            self.assertIsNone(main.main())
            self.assertEqual(keys.moveTo.call_count, 2)
            keys.click.assert_not_called()
            cam.release.assert_called_once()

    def test_canvas(self):
        import showcase as studio
        with ExitStack() as stack:
            cv = studio.cv
            for method in ("namedWindow", "destroyAllWindows", "resizeWindow",
                           "setMouseCallback", "imshow"):
                stack.enter_context(patch.object(cv, method))
            stack.enter_context(patch.object(cv, "getWindowProperty", return_value=1))
            write = stack.enter_context(patch.object(studio.Path, "write_bytes"))
            stack.enter_context(patch.object(studio.Path, "mkdir"))
            keys = iter("eszs")
            def read_key(delay):
                return ord(next(keys)) if cv.imshow.call_count <= 4 else 27
            stack.enter_context(patch.object(cv, "waitKey", side_effect=read_key))
            read = Mock(side_effect=[((40, 40), pose, None) for pose in
                                    ("PINCH", "PINCH", "POINT", "POINT", "POINT")])
            stack.enter_context(patch.object(studio, "camera", return_value=read))
            studio.run(SimpleNamespace(mouse=False, camera=0, ink=True), stack)
            images = [cv.imdecode(np.frombuffer(c.args[0], np.uint8), 1) for c in write.call_args_list]
            self.assertTupleEqual(tuple(images[0][40, 40]), studio.PANEL)
            self.assertTupleEqual(tuple(images[1][40, 40]), studio.MINT)

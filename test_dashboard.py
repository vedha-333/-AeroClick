"""Desktop launcher checks. No camera or mouse injection."""
from contextlib import ExitStack
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch
import dashboard as app


class DashboardTests(unittest.TestCase):
    def test_preferences(self):
        path = Mock()
        path.read_text.return_value = '{"camera":1,"level":2,"mouse":true}'
        self.assertEqual(app.preferences(path), (1, 2, True))
        for bad in ('{}', 'invalid', '{"camera":-1,"level":0,"mouse":true}'):
            path.read_text.return_value = bad
            self.assertEqual(app.preferences(path), (0, 1, False))

    def test_modes(self):
        self.assertEqual(app.command("control", 3, 0, True)[1:],
                         ["main.py", "--camera", "3", "--sensitivity", "0"])
        self.assertEqual(app.command("ink", 1, 0, True)[1:], ["showcase.py", "--mouse", "--ink"])
        self.assertEqual(app.command("targets", 2, 0, False)[1:], ["showcase.py", "--camera", "2"])

    def test_dashboard(self):
        root = app.tk.Tk()
        root.withdraw()
        self.addCleanup(root.destroy)
        dashboard = app.Dashboard(root)
        for page in (dashboard.guide, dashboard.settings, dashboard.home):
            page()
            root.update_idletasks()
            self.assertLessEqual(root.winfo_reqheight(), 710)
        with patch.object(app.subprocess, "Popen") as spawn, patch.object(root, "deiconify") as show, \
                patch.object(root, "lift"), patch.object(root, "after"):
            dashboard.launch("ink")
            dashboard.launch("targets")
            spawn.assert_called_once()
            spawn.return_value.poll.return_value = 0
            dashboard.wait()
            show.assert_called_once()
            self.assertIsNone(dashboard.child)

    def test_studio_frames(self):
        import showcase
        for ink, title in ((True, "AIR CANVAS"), (False, "PRECISION")):
            with ExitStack() as stack:
                for method in ("namedWindow", "destroyAllWindows", "resizeWindow",
                               "setMouseCallback", "imshow", "VideoCapture"):
                    stack.enter_context(patch.object(showcase.cv, method))
                stack.enter_context(patch.object(showcase.cv, "waitKey", return_value=27))
                label = stack.enter_context(patch.object(showcase, "label", wraps=showcase.label))
                showcase.run(SimpleNamespace(mouse=True, ink=ink), stack)
                showcase.cv.VideoCapture.assert_not_called()
                self.assertIn(title, label.call_args_list[1].args[1])


if __name__ == "__main__":
    unittest.main()

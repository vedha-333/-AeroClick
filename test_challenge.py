import unittest

from challenge import Challenge, TARGETS, RADIUS


class ChallengeTests(unittest.TestCase):
    def test_wait_for_first_hit(self):
        game = Challenge()
        self.assertEqual(game.update(game.target, 12), 0)
        self.assertEqual(game.elapsed(12.2), 0)
        game.update(game.target, 12.5)
        self.assertEqual(game.hits, 1)
        self.assertEqual(game.elapsed(14), 1.5)

    def test_break_hold(self):
        for point in (None, (0, 0)):
            game = Challenge()
            game.update(game.target, 0)
            game.update(point, .3)
            self.assertEqual(game.update(game.target, .6), 0)
            self.assertEqual(game.hits, 0)

    def test_edge_counts_once(self):
        game = Challenge()
        x, y = game.target
        for now in (0, .5, 1, 1.5):
            game.update((x + RADIUS, y), now)
        self.assertEqual(game.hits, 1)

    def test_finish_freezes_time(self):
        game = Challenge()
        for index, target in enumerate(TARGETS):
            game.update(target, index)
            game.update(target, index + .5)
        self.assertIsNone(game.target)
        self.assertEqual(game.update(TARGETS[-1], 60), 0)
        self.assertEqual(game.elapsed(100), len(TARGETS) - 1)


if __name__ == "__main__":
    unittest.main()

"""Checks the rules, and that what is on the screen is what the automata did

    python3 -m unittest discover test
"""

import asyncio
import os
import sys
import unittest
from itertools import product
from pathlib import Path

os.environ["SDL_VIDEODRIVER"] = "dummy"     # no window
sys.path.insert(0, str(Path(__file__).parent.parent))

import numpy
import pygame

from src import constants
from src.automata import Automata, one_cell, random_cells
from src.game import Game
from src.rules import KINDS, rule_number, rule_table


def slow_update(kind, number, state, wrap):
    """One cell after the other, straight from the definition"""
    colors = KINDS[kind].colors
    new_state = []
    for cell in range(len(state)):
        frame = []
        for neighbour in (cell - 1, cell, cell + 1):
            inside = 0 <= neighbour < len(state)
            frame.append(int(state[neighbour % len(state)]) if inside or wrap else 0)
        case = int("".join(map(str, frame)), 2) if kind == "elementary" else sum(frame)
        digits = numpy.base_repr(number, colors).zfill(KINDS[kind].cases)
        new_state.append(int(digits[-1 - case]))
    return new_state


class TestRules(unittest.TestCase):

    def test_numbers(self):
        for kind in KINDS:
            for number in range(KINDS[kind].count):
                self.assertEqual(rule_number(kind, rule_table(kind, number)), number)

    def test_tables_of_the_first_version(self):
        # these were written out by hand in constants.py, for 111, 110, 101, ... and for sums 6, 5, 4, ...
        self.assertEqual(list(rule_table("elementary", 110))[::-1], [0, 1, 1, 0, 1, 1, 1, 0])
        self.assertEqual(list(rule_table("elementary", 22))[::-1], [0, 0, 0, 1, 0, 1, 1, 0])
        self.assertEqual(list(rule_table("totalistic", 777))[::-1], [1, 0, 0, 1, 2, 1, 0])
        self.assertEqual(list(rule_table("totalistic", 2049))[::-1], [2, 2, 1, 0, 2, 2, 0])


class TestAutomata(unittest.TestCase):

    def test_update_is_the_definition(self):
        for kind, wrap in product(KINDS, (True, False)):
            step = 1 if kind == "elementary" else 13
            for number in range(0, KINDS[kind].count, step):
                state = random_cells(31, KINDS[kind].colors, seed=number)
                automata = Automata(kind, number, state, wrap)
                for _ in range(3):
                    expected = slow_update(kind, number, automata.curr_state, wrap)
                    self.assertEqual(list(automata.update()), expected, (kind, number, wrap))

    def test_rule_90_is_pascals_triangle(self):
        automata = Automata("elementary", 90, one_cell(129))
        pascal = [1]
        for row in range(1, 64):
            pascal = [a + b for a, b in zip([0] + pascal, pascal + [0])]
            found = automata.update()[64 - row:64 + row + 1]
            self.assertEqual(list(found[::2]), [value % 2 for value in pascal])
            self.assertEqual(found[1::2].sum(), 0)

    def test_fewer_colors(self):
        automata = Automata("totalistic", 777, numpy.array([0, 1, 2, 2, 1, 0]))
        automata.set_rule("elementary", 204)    # changes nothing
        self.assertEqual(list(automata.update()), [0, 1, 1, 1, 1, 0])


class TestGame(unittest.TestCase):

    def setUp(self):
        self.game = Game(301, 200)

    def screen(self):
        return pygame.surfarray.array3d(self.game.screen)

    def assert_screen_is_picture(self):
        """What was drawn little by little is the same as all of it drawn at once"""
        self.game.draw()
        little_by_little = self.screen()
        self.game.stale = True
        self.game.draw()
        numpy.testing.assert_array_equal(little_by_little, self.screen())

    def test_live(self):
        for kind, rule, _ in constants.GAME_PRESETS:
            for cell_size in (1, 4, 6, 20):
                self.game.set_cell_size(cell_size)
                self.game.set_rule(kind, rule)
                self.game.restart()
                self.game.draw()
                for frame in range(150):
                    self.game.update(0.01 + 0.05 * (frame % 3))
                    self.game.draw()
                self.assertEqual(self.game.num_drawn, len(self.game.picture))
                self.assert_screen_is_picture()

    def test_live_is_instant(self):
        self.game.set_rule("elementary", 30)
        self.game.set_random_start(True)
        rows = len(self.game.picture)
        while self.game.num_drawn < rows:
            self.game.update(1 / self.game.speed)
        live = self.game.picture.copy()
        self.game.set_instant(True)
        numpy.testing.assert_array_equal(live, self.game.picture)

    def test_new_rule_keeps_the_old_rows(self):
        while self.game.num_drawn < 20:
            self.game.update(1 / self.game.speed)
        before = self.game.picture[:20].copy()
        self.game.set_rule("totalistic", 777)
        self.game.update(5.5 / self.game.speed)
        numpy.testing.assert_array_equal(before, self.game.picture[:20])
        self.assertEqual(self.game.num_drawn, 25)
        expected = Automata("totalistic", 777, before[-1])
        for row in range(20, 25):
            numpy.testing.assert_array_equal(self.game.picture[row], expected.update())
        self.assert_screen_is_picture()

    def test_never_stops(self):
        # the first version ended with an IndexError after 500 rows
        for _ in range(3000):
            self.game.update(1.01 / self.game.speed)
        self.assertEqual(self.game.num_drawn, len(self.game.picture))

    def test_drawing_on_a_row(self):
        size, left = self.game.cell_size, self.game.left
        for instant in (False, True):
            self.game.set_instant(instant)
            row = self.game.active_row
            self.game.press(left + 3 * size, 0)
            self.game.drag(left + 7 * size, 0)
            self.game.release()
            self.assertEqual(list(self.game.picture[row, 2:9]), [0, 1, 1, 1, 1, 1, 0])
            self.assert_screen_is_picture()
            self.game.press(left + 5 * size, 0)     # takes it away again
            self.game.release()
            self.assertEqual(self.game.picture[row, 5], 0)

    def test_run_with_keys(self):
        """The whole loop, as on the desktop"""
        keys = [pygame.K_RIGHT, pygame.K_t, pygame.K_i, pygame.K_l, pygame.K_i, pygame.K_n, pygame.K_s, pygame.K_w,
                pygame.K_EQUALS, pygame.K_MINUS, pygame.K_UP, pygame.K_DOWN, pygame.K_r, pygame.K_SPACE]
        rules = []

        async def next_frame():
            rules.append((self.game.kind, self.game.rule))
            if keys:
                pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=keys.pop(0)))
            else:
                pygame.event.post(pygame.event.Event(pygame.QUIT))

        asyncio.run(self.game.run(next_frame))
        self.assertEqual(rules[:3], [("elementary", 110), ("elementary", 111), ("totalistic", 111)])
        self.assertEqual(rules[-1], ("elementary", 30))         # the next one in GAME_PRESETS
        self.assertTrue(self.game.paused and self.game.random_start and self.game.light and not self.game.wrap)

    def test_resize(self):
        while self.game.num_drawn < 30:
            self.game.update(1 / self.game.speed)
        newest = self.game.picture[29].copy()
        self.game.set_size(301, 120)                # less high, the newest rows stay
        numpy.testing.assert_array_equal(self.game.picture[self.game.num_drawn - 1], newest)
        self.assert_screen_is_picture()
        self.game.set_size(500, 300)                # wider, so it starts over
        self.assertEqual(self.game.num_drawn, 1)
        self.assert_screen_is_picture()


if __name__ == "__main__":
    unittest.main()

"""The window, and everything that happens in it
"""

import asyncio
import sys
import time

import numpy
import pygame

from src import constants
from src.automata import Automata, one_cell, random_cells
from src.rules import KINDS

ON_THE_WEB = sys.platform == "emscripten"
GRID = 4                                # added to the colors of the pixels on the grid


class Game:
    """The game object

    Row after row, the picture is the history of the automata. There are two ways to draw it:
    - live, one row after the other. When it is full, the oldest row goes away
    - instant, all of it at once, and again whenever anything changes
    """

    def __init__(self, width=constants.GAME_SCREEN_SIZE[0], height=constants.GAME_SCREEN_SIZE[1]):
        pygame.init()
        pygame.display.set_caption("Cellular Automata")
        self.game_running = True

        # Settings
        self.kind = constants.GAME_DEFAULT_KIND
        self.rule = constants.GAME_DEFAULT_RULE
        self.cell_size = constants.GAME_DEFAULT_CELL_SIZE
        self.speed = constants.GAME_DEFAULT_SPEED
        self.instant = False
        self.random_start = False
        self.wrap = True
        self.light = False
        self.paused = False

        self.preset = 0
        self.seed = 0
        self.pen = None                 # the color being drawn with, while the mouse is down

        self.fresh = True               # something on the screen has not been shown yet
        self.set_size(width, height)

    # ------------------------------------------------------------------------
    # Settings, these are also what the menu of the web version calls
    # ------------------------------------------------------------------------

    def set_size(self, width: int, height: int):
        """The size of the window, in pixels"""
        # on the web, the page says when there is a new size
        flags = 0 if ON_THE_WEB else pygame.RESIZABLE
        self.screen = pygame.display.set_mode((width, height), flags)
        self._fit()

    def set_cell_size(self, cell_size: int):
        self.cell_size = _limit(cell_size, 1, constants.GAME_MAX_CELL_SIZE)
        self._fit()

    def set_rule(self, kind: str, rule: int):
        """Live, the rows that are there stay, and the next ones follow the new rule"""
        self.kind = kind
        self.rule = _limit(rule, 0, KINDS[kind].count - 1)
        if self.instant:
            self._start()
        else:
            self.automata.set_rule(self.kind, self.rule)

    def set_random_start(self, random_start: bool):
        self.random_start = random_start
        self._new_first_row()
        self._start()

    def set_wrap(self, wrap: bool):
        self.wrap = wrap
        if self.instant:
            self._start()
        else:
            self.automata.wrap = wrap

    def set_instant(self, instant: bool):
        self.instant = instant
        self._start()

    def set_speed(self, speed: float):
        self.speed = _limit(speed, 1, constants.GAME_MAX_SPEED)

    def set_paused(self, paused: bool):
        self.paused = paused

    def set_light(self, light: bool):
        self.light = light
        self.stale = True

    def restart(self):
        """From the first row again. If that is a random one, from another one"""
        self.seed += 1
        self._new_first_row()
        self._start()

    def set_preset(self, preset: int):
        self.preset = preset % len(constants.GAME_PRESETS)
        self.kind, self.rule, self.random_start = constants.GAME_PRESETS[self.preset]
        self.restart()

    # ------------------------------------------------------------------------
    # The picture
    # ------------------------------------------------------------------------

    def _fit(self):
        """Finds how many cells there is space for"""
        width, height = self.screen.get_size()
        num_cells = -(-width // self.cell_size)
        num_cells += 1 - num_cells % 2                          # odd, so that there is a middle one
        self.left = (width - num_cells * self.cell_size) // 2   # the outer ones can be cut off
        num_rows = max(2, height // self.cell_size)

        old = getattr(self, "picture", None)
        if old is not None and old.shape[1] == num_cells and not self.instant:
            # only the height is new, like when a phone hides its address bar
            kept = old[max(0, self.num_drawn - num_rows):self.num_drawn]
            self.picture = numpy.zeros((num_rows, num_cells), numpy.uint8)
            self.picture[:len(kept)] = kept
            self.num_drawn = len(kept)
            self.stale = True
            return

        self.picture = numpy.zeros((num_rows, num_cells), numpy.uint8)
        self._new_first_row()
        self._start()

    def _new_first_row(self):
        num_cells = self.picture.shape[1]
        if self.random_start:
            self.first_row = random_cells(num_cells, KINDS[self.kind].colors, self.seed)
        else:
            self.first_row = one_cell(num_cells)

    def _start(self):
        """Draws from the first row again"""
        self.automata = Automata(self.kind, self.rule, self.first_row, self.wrap)
        self.picture[:] = 0
        self.picture[0] = self.automata.curr_state
        self.num_drawn = 1
        self.due = 0.0                  # rows that should have been there by now
        if self.instant:
            for row in range(1, len(self.picture)):
                self.picture[row] = self.automata.update()
            self.num_drawn = len(self.picture)
        self.stale = True               # all of the picture has to be drawn again

    @property
    def active_row(self) -> int:
        """The row that decides what comes next, and that can be drawn on"""
        return 0 if self.instant else self.num_drawn - 1

    def update(self, dt: float):
        """Adds the rows for the time that has passed

        Args:
            dt (float): The time from the last update, in seconds
        """
        if self.instant or self.paused or self.pen is not None:
            return
        self.due += dt * self.speed
        new_rows = min(int(self.due), len(self.picture))
        self.due -= int(self.due)
        if new_rows == 0:
            return

        # make space for them
        extra = max(0, self.num_drawn + new_rows - len(self.picture))
        if extra:
            self.picture[:-extra] = self.picture[extra:].copy()
            self.num_drawn -= extra
        first = max(0, self.num_drawn - 1)      # the last one is not the active one any more
        for _ in range(new_rows):
            self.picture[self.num_drawn] = self.automata.update()
            self.num_drawn += 1

        if not self.stale:
            if extra:
                self.screen.scroll(0, -extra * self.cell_size)
            self._draw_rows(first, self.num_drawn)
            self.fresh = True

    def press(self, x: int, y: int):
        """Draws a cell on the active row, or takes it away if there is one"""
        cell = self._cell_at(x)
        most = KINDS[self.kind].colors - 1
        self.pen = 0 if self.picture[self.active_row, cell] else most
        self.last_cell = cell
        self.drag(x, y)

    def drag(self, x: int, y: int):
        if self.pen is None:
            return
        cell = self._cell_at(x)
        first, last = sorted((self.last_cell, cell))
        self.last_cell = cell
        if self.instant:
            self.first_row = self.picture[0].copy()
            self.first_row[first:last + 1] = self.pen
            self._start()
        else:
            self.automata.curr_state[first:last + 1] = self.pen
            self.picture[self.active_row] = self.automata.curr_state
            self._draw_rows(self.active_row, self.num_drawn)
            self.fresh = True

    def release(self):
        self.pen = None

    def _cell_at(self, x: int) -> int:
        return _limit((x - self.left) // self.cell_size, 0, self.picture.shape[1] - 1)

    # ------------------------------------------------------------------------
    # Draw
    # ------------------------------------------------------------------------

    @property
    def theme(self) -> dict:
        return constants.THEME_LIGHT if self.light else constants.THEME_DARK

    def _palette(self, active: bool):
        """The color of 0, 1 and 2, and from GRID on the same ones on a line between cells"""
        white, grey, black = self.theme["cells"]
        if active:
            black = self.theme["active"]
            grey = _mix(white, black, 0.5)
        if KINDS[self.kind].colors == 2:
            grey = black
        colors = [white, grey, black]
        lines = [_mix(color, self.theme["grid"], constants.GAME_GRID_OPACITY) for color in colors]
        return colors + [white] * (GRID - len(colors)) + lines

    def _draw_cells(self, first: int, last: int, active: bool = False):
        """Rows of the picture from `first`, up to but without `last`"""
        size = self.cell_size
        cells = self.picture[first:last].T
        small = pygame.Surface(cells.shape, depth=8)
        pygame.surfarray.blit_array(small, cells)
        big = pygame.transform.scale(small, (cells.shape[0] * size, cells.shape[1] * size))
        if size >= constants.GAME_MIN_CELL_SIZE_FOR_GRID:
            pixels = pygame.surfarray.pixels2d(big)
            pixels[size - 1::size, :] |= GRID
            pixels[:, size - 1::size] |= GRID
            del pixels                  # the surface is locked for as long as it is there
        big.set_palette(self._palette(active))
        self.screen.blit(big, (self.left, first * size))

    def _draw_rows(self, first: int, last: int):
        self._draw_cells(first, last)
        if first <= self.active_row < last:
            self._draw_cells(self.active_row, self.active_row + 1, active=True)

    def draw(self) -> bool:
        """Draws what is new on the screen, and returns if there was anything"""
        if self.stale:
            self.screen.fill(self.theme["cells"][0])
            self._draw_rows(0, len(self.picture))
            self.stale = False
            self.fresh = True
        if not self.fresh:
            return False
        pygame.display.flip()
        self.fresh = False
        return True

    # ------------------------------------------------------------------------
    # Run
    # ------------------------------------------------------------------------

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.game_running = False
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                self.press(*event.pos)
            elif event.type == pygame.MOUSEMOTION:
                self.drag(*event.pos)
            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                self.release()
            elif event.type == pygame.VIDEORESIZE and not ON_THE_WEB:
                self.set_size(event.w, event.h)
            elif event.type == pygame.KEYDOWN and not ON_THE_WEB:
                self.handle_key(event.key)

    def handle_key(self, key: int):
        """On the web, the page around the canvas has the same keys"""
        kinds = list(KINDS)
        actions = {
            pygame.K_RIGHT: lambda: self.set_rule(self.kind, (self.rule + 1) % KINDS[self.kind].count),
            pygame.K_LEFT: lambda: self.set_rule(self.kind, (self.rule - 1) % KINDS[self.kind].count),
            pygame.K_UP: lambda: self.set_speed(self.speed * 1.25),
            pygame.K_DOWN: lambda: self.set_speed(self.speed / 1.25),
            pygame.K_EQUALS: lambda: self.set_cell_size(self.cell_size + 1),
            pygame.K_MINUS: lambda: self.set_cell_size(self.cell_size - 1),
            pygame.K_SPACE: lambda: self.set_paused(not self.paused),
            pygame.K_n: lambda: self.set_preset(self.preset + 1),
            pygame.K_t: lambda: self.set_rule(kinds[1 - kinds.index(self.kind)], self.rule),
            pygame.K_i: lambda: self.set_instant(not self.instant),
            pygame.K_s: lambda: self.set_random_start(not self.random_start),
            pygame.K_w: lambda: self.set_wrap(not self.wrap),
            pygame.K_l: lambda: self.set_light(not self.light),
            pygame.K_r: self.restart,
        }
        if key in actions:
            actions[key]()

    async def run(self, next_frame=None):
        """Runs the game

        Args:
            next_frame: Has to be awaited between two frames. On the web, the browser decides how long that is
        """
        clock = pygame.time.Clock()
        pygame.key.set_repeat(300, 40)
        last = time.perf_counter()
        while self.game_running:
            self.handle_events()
            now = time.perf_counter()
            self.update(min(now - last, 0.1))   # it does not jump ahead after a break
            last = now
            self.draw()

            if next_frame is not None:
                await next_frame()
            else:
                pygame.display.set_caption(f"Cellular Automata, {self.kind} rule {self.rule}")
                clock.tick(constants.GAME_FRAME_RATE)
                await asyncio.sleep(0)
        self.quit()

    def quit(self):
        pygame.quit()


def _limit(value, low, high):
    return max(low, min(value, high))


def _mix(one, other, amount: float):
    """A color in between, from `one` at 0 to `other` at 1"""
    return tuple(round(a + (b - a) * amount) for a, b in zip(one, other))

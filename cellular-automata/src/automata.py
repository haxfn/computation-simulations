"""Works on the updation of the state
"""

import numpy

from src.rules import KINDS, rule_table


def one_cell(num_cells: int) -> numpy.ndarray:
    """A single black cell in the middle"""
    row = numpy.zeros(num_cells, numpy.uint8)
    row[num_cells // 2] = 1
    return row


def random_cells(num_cells: int, colors: int, seed: int) -> numpy.ndarray:
    """Every color is as likely as the others. The same for the same seed"""
    return numpy.random.default_rng(seed).integers(0, colors, num_cells, numpy.uint8)


class Automata:
    """A row of cells, that all change at once
    """

    def __init__(self, kind: str, number: int, init_state: numpy.ndarray, wrap: bool = True):
        """The automata object, with a specific rule and initial state

        Args:
            kind (str): One of the KINDS of rules
            number (int): The number of the rule
            init_state (numpy.ndarray): The initial color of each cell
            wrap (bool): The first and last cells are neighbours. Otherwise there are only white cells outside
        """
        self.wrap = wrap
        self.set_state(init_state)
        self.set_rule(kind, number)

    def set_state(self, state: numpy.ndarray):
        self.curr_state = numpy.array(state, numpy.uint8)
        # with one more cell on both sides
        self._padded = numpy.zeros(len(state) + 2, numpy.uint8)

    def set_rule(self, kind: str, number: int):
        """The next updates use this rule, from the state that is there now"""
        self.kind, self.number = kind, number
        self.table = rule_table(kind, number)
        # there is no grey with only two colors
        numpy.minimum(self.curr_state, KINDS[kind].colors - 1, out=self.curr_state)

    def update(self) -> numpy.ndarray:
        """Moves all the cells on by one step, and returns them"""
        padded = self._padded
        padded[1:-1] = self.curr_state
        padded[0] = self.curr_state[-1] if self.wrap else 0
        padded[-1] = self.curr_state[0] if self.wrap else 0

        left, itself, right = KINDS[self.kind].weights
        self.curr_state = self.table[left * padded[:-2] + itself * padded[1:-1] + right * padded[2:]]
        return self.curr_state

"""Rules, by the numbers that Stephen Wolfram gave them in "A New Kind of Science"

A rule is a table with the next color of a cell for each case it can be in. The
colors in the table are the digits of the number of the rule, with the last case
first.
"""

from typing import NamedTuple, Tuple

import numpy


class Kind(NamedTuple):
    """What decides the next color of a cell"""

    colors: int                     # 0 is white, the last one is black
    weights: Tuple[int, int, int]   # case = weights * (left, itself, right)
    cases: int

    @property
    def count(self) -> int:
        """How many rules of this kind there are"""
        return self.colors ** self.cases


KINDS = {
    # each of the 8 patterns of three cells is a case
    "elementary": Kind(colors=2, weights=(4, 2, 1), cases=8),
    # only the sum (or the average) of the three cells matters, from 0 to 6
    "totalistic": Kind(colors=3, weights=(1, 1, 1), cases=7),
}


def rule_table(kind: str, number: int) -> numpy.ndarray:
    """The next color for each case, rule 110 is [0, 1, 1, 1, 0, 1, 1, 0]"""
    colors, _, cases = KINDS[kind]
    return numpy.array([number // colors ** case % colors for case in range(cases)], numpy.uint8)


def rule_number(kind: str, table) -> int:
    """The other way around"""
    return sum(int(color) * KINDS[kind].colors ** case for case, color in enumerate(table))

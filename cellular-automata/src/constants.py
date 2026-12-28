"""Defaults and colors
"""

GAME_SCREEN_SIZE = (1200, 800)
GAME_FRAME_RATE = 60

# What it starts with. The menu of the web version changes these too, see web/index.html
GAME_DEFAULT_KIND = "elementary"
GAME_DEFAULT_RULE = 110
GAME_DEFAULT_CELL_SIZE = 6      # in pixels
GAME_DEFAULT_SPEED = 40         # rows in a second

GAME_MAX_CELL_SIZE = 20
GAME_MAX_SPEED = 240

# Below this size the lines between the cells would be all there is to see
GAME_MIN_CELL_SIZE_FOR_GRID = 5
GAME_GRID_OPACITY = 0.25

# Rules worth a look: the kind, the number, and if it should start with random cells
GAME_PRESETS = (
    ("elementary", 110, False),     # can compute anything a computer can
    ("elementary", 30, False),      # looks random, from a single cell
    ("elementary", 90, False),      # the Sierpinski triangle
    ("elementary", 22, False),      # was labelled rule 90 here by mistake
    ("elementary", 184, True),      # cars in traffic
    ("totalistic", 777, False),
    ("totalistic", 2049, False),
    ("totalistic", 1599, False),    # settles down only after about 8280 rows
)

# Colors of the cells, and of the row that can be drawn on
THEME_LIGHT = {
    "cells": ((255, 255, 255), (138, 139, 141), (17, 17, 17)),
    "active": (226, 92, 4),
    "grid": (120, 126, 138),
}
THEME_DARK = {
    "cells": ((7, 8, 11), (104, 110, 122), (232, 235, 241)),
    "active": (255, 138, 43),
    "grid": (120, 126, 138),
}

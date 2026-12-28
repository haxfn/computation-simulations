# Cellular Automata

A row of cells, where each cell looks at itself and its two neighbours to decide its next color. One row below the other, they make a picture. It is written in Python, with Pygame and numpy, and the same code runs in the browser.

### [Open it in the browser](https://haxfn.pages.dev/cellular-automata/)

[![Rule 30, a triangle full of smaller ones, from a single cell](web/preview.png)](https://haxfn.pages.dev/cellular-automata/)

## Introduction:

The purpose of this project is to provide a comprehensive tool to experiment with cellular and mobile automata.

## Rules

A rule says what every case turns into, and is known by one number, as in Stephen Wolfram's "A New Kind of Science":

- **Two colors** (elementary): three cells can be in 8 cases, from `111` to `000`. What they turn into, written one after the other, is the number in binary. `01101110` is rule 110. There are 256 of them.
- **Three colors** (totalistic): only the sum of the three cells matters, from 6 to 0. The number is in base 3, `1001210` is code 777. There are 2187 of them.

## Usage

```bash
pip install -r requirements.txt
python3 main.py
```

Click or drag to draw cells on the orange row. That is the newest row when drawing live, and the first one when drawing instantly. On the web everything is also in the menu, and the settings are remembered.

| Key | What it does |
|---|---|
| `←` / `→` | Previous / next rule. The rows that are there stay, and the next ones follow the new rule |
| `N` | The next one of a few rules worth a look |
| `T` | Two or three colors |
| `I` | Drawing: live, row after row, or instant, all of it at once and again after every change |
| `S` | First row: one cell, or random |
| `W` | Edges: joined to each other, or with only white cells outside |
| `+` / `-` | Larger / smaller cells |
| `↑` / `↓` | Faster / slower |
| `SPACE` | Pause |
| `R` | Start over |
| `L` | Light or dark |
| `M` | Menu (web) |

What it starts with is in `src/constants.py`.

## Building for the web

```bash
./web/build.sh
python3 -m http.server --directory build-web/site
```

The page loads Python itself from [Pyodide](https://pyodide.org), about 10 MB, and then runs the same `src/` as the desktop.

`python3 -m unittest discover test` checks the rules against their definition, and the screen against the automata.

| File | What is in it |
|---|---|
| `src/rules.py` | From the number of a rule to its table, and back |
| `src/automata.py` | The row of cells, and how it changes |
| `src/game.py` | The window, input, and drawing the rows |
| `web/index.html` | The page and menu around it, on the web |

## Examples images and videos

Code 2049, called 2409 in the name of the file:

![main-2-rule-2409](https://user-images.githubusercontent.com/95016059/224503561-bd821660-4b69-4b32-8c89-072dae1143e3.jpg)

Rule 110, called 90 in the name of the file:

![main-1-rule-90](https://user-images.githubusercontent.com/95016059/224503557-4e00dec4-dc40-411a-ba3d-3dddde352571.jpg)

The first videos, of rule 90, code 777 and code 2049:

https://user-images.githubusercontent.com/95016059/224503537-8b4bc288-1ca1-4ed6-ad17-b034696eba6c.mov

https://user-images.githubusercontent.com/95016059/224503543-693709ce-f2c1-4ef1-9ae3-fde112752639.mov

https://user-images.githubusercontent.com/95016059/224503546-58214c20-5693-481d-a5d4-7faa013e6d6d.mov

https://user-images.githubusercontent.com/95016059/224503548-b7c5b6bf-83ad-4ea4-8d8e-0912c13fe8c3.mov

## Goals:

One-dimensional cellular automata are a class of mathematical models that simulate the behavior of a line of cells, where each cell can have one of a finite number of states. At each time step, the state of each cell is updated based on the state of its neighbors according to a set of rules. These rules are often specified using a lookup table, which maps the current state of a cell and its neighbors to a new state. One-dimensional cellular automata have applications in a variety of fields, including physics, computer science, and biology. The goal of this project is to provide an implementation of a one-dimensional cellular automaton in Python that allows users to explore different rules and initial conditions, and to visualize the evolution of the system over time.

## Contribution Guidelines:

To contribute to the project, users should follow these guidelines:

- Fork the project repository.
- Make the desired changes.
- Submit a pull request.
- Wait for feedback and approval from the project maintainers.

## Conclusion:

In conclusion, this project was inspired by the groundbreaking work of Stephen Wolfram in "A New Kind of Science". It aimed to explore the fundamental principles of cellular automata and its potential applications in various fields, including computer science, physics, biology, and social sciences. Through the implementation of various algorithms and simulations, this project provided valuable insights into the behavior of cellular automata and their potential implications for real-world phenomena. While there is still much to be explored in this field, the findings of this project serve as a strong foundation for future research and experimentation. Overall, this project represents a significant step forward in our understanding of cellular automata and their potential applications in a wide range of fields.

## License

This project is licensed under the terms of the MIT license.

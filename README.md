# scriptu

A collection of small one-off scripts I use day to day.

## Running a script

Every script is run with [uv](https://docs.astral.sh/uv/):

```sh
uv run <script>.py [arguments]
```

Each script lists its own Python version and dependencies in an inline
metadata block at the top ([PEP 723](https://peps.python.org/pep-0723/)):

```python
# /// script
# requires-python = ">=3.10"
# dependencies = ["openpyxl", "pyyaml"]
# ///
```

`uv run` reads that block, sets up a cached environment with those
dependencies and runs the script in it. Nothing is installed into the
system Python and no virtual environment needs managing.

## Scripts

| Script | What it does | Example |
|---|---|---|
| `bmi-calculator.py` | Calculates BMI from weight (kg) and an optional height (cm). | `uv run bmi-calculator.py 70 175` |
| `export_books.py` | Exports the book notes in an Obsidian vault's `Books/` folder (notes with `type: book`) to an xlsx file, with all properties and the `## Comments` section. | `uv run export_books.py --vault <vault> --out ~/Downloads/Books.xlsx` |

## Adding a script

1. Put the inline metadata block at the top, listing any third-party packages.
2. Add a usage line in the module docstring.
3. Add a row to the table above.

## License

MIT, see [LICENSE](LICENSE).

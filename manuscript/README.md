# Hardin's alphabet comparisons and sharp recurrences for constant-stress arrays

Haobo Ma and Wenlin Zhang. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

## Build

Run `tectonic note.tex` with Tectonic 0.17.0, or run `pdflatex note.tex` twice.

## Check the integer calculations

Run `python3 verify.py` with Python 3.9 or newer. It uses only the standard library. The output gives the coefficient lists in ascending shift order, the 23 initial terms of A235270, the twelve zero residuals, and the seven nonzero factor-deletion residuals used in the square-diagonal proof. The script also compares the four 3-by-3 table prefixes with exact row-transfer counts and checks the axis equations at widths 2 through 4 using the terms with indices 1 through 22.

The checkerboard and axis minimality arguments are written proofs. The diagonal proof uses the degree-23 root-product polynomial and exact initial values. The note identifies the pinned Lean declarations for the checkerboard identity, listed alphabet equalities and particular recurrence equations. The separate deficit-two results are in Ma and Zhang, [*Hardin's recurrences for constant-stress arrays*, version 2](https://mathesis-omega-research.apps.chrono-ai.fun/papers/hardin-a235281-diagonal-recurrence?version=2).

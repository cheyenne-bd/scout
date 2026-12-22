"""Compare predictions with real sales, and adjust what each signal is worth. No AI is used here.

Each signal is worth a number of sales over eight weeks when it's at full strength. Scout starts
with a guess and finds the values that best fit both the guess and the real results (ridge
regression). A few results move it a little, and many move it further.

Lessons are worked out again from the full list of results every time, so nothing is hidden.
They change points only. They can't switch off a rule in signals.py.
"""
from dataclasses import dataclass, field

MOST = {"People are buying": 30, "Interest is growing": 20, "Room for a newcomer": 20, "Profit per sale": 10, "A problem to fix": 20}
START = {k: .4 * v for k, v in MOST.items()}  # a guess: a perfect idea sells 40 copies in eight weeks
PLAIN = {"People are buying": "Strong buying today", "Interest is growing": "Growing interest", "Room for a newcomer": "Room for a new seller",
         "Profit per sale": "Good profit per sale", "A problem to fix": "Fixing what buyers complain about"}
WEEKS = 8
TRUST = 1.0   # how strongly Scout holds on to its starting guess
ENOUGH = 5    # with fewer results than this, Scout says it is still guessing


def strengths(points):
    return [points[k] / MOST[k] for k in MOST]


@dataclass
class Lessons:
    worth: dict = field(default_factory=lambda: dict(START))
    results: int = 0

    def expect(self, points):
        return round(sum(w * s for w, s in zip(self.worth.values(), strengths(points))))

    def score(self, points):
        """Out of 100, where 100 means every signal is at full strength."""
        best = sum(self.worth.values())
        return round(100 * sum(w * s for w, s in zip(self.worth.values(), strengths(points))) / best) if best else 0

    @property
    def confidence(self):
        return "Still guessing" if self.results < ENOUGH else "Based on a few results" if self.results < 20 else "Based on a good history"

    def summary(self):
        moved = sorted(((self.worth[k] - START[k], k) for k in MOST), key=lambda x: -abs(x[0]))
        return [f"{PLAIN[k]} seems to add about {self.worth[k]:.0f} sales. The first guess was {START[k]:.0f}" for d, k in moved if abs(d) >= 1.5]


def solve(rows, right):
    """Solve a small set of linear equations."""
    size = len(right)
    m = [list(row) + [value] for row, value in zip(rows, right)]
    for i in range(size):
        pivot = max(range(i, size), key=lambda r: abs(m[r][i]))
        m[i], m[pivot] = m[pivot], m[i]
        for r in range(size):
            if r != i:
                factor = m[r][i] / m[i][i]
                m[r] = [a - factor * b for a, b in zip(m[r], m[i])]
    return [m[i][size] / m[i][i] for i in range(size)]


def learn(history, kind):
    """Only finished results that came with a prediction can teach Scout anything."""
    size = len(MOST)
    rows = [[TRUST * (i == j) for j in range(size)] for i in range(size)]
    right, used = [0.0] * size, 0
    for r in history:
        if r.kind != kind or r.points is None or r.weeks_on_sale < WEEKS or r.points.keys() != MOST.keys():
            continue
        x = strengths(r.points)
        surprise = r.sold * WEEKS / r.weeks_on_sale - sum(w * s for w, s in zip(START.values(), x))
        for i in range(size):
            right[i] += x[i] * surprise
            for j in range(size):
                rows[i][j] += x[i] * x[j]
        used += 1
    if not used:
        return Lessons()
    return Lessons({k: max(0.0, START[k] + change) for k, change in zip(MOST, solve(rows, right))}, used)

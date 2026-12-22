"""Six rounds of Scout learning from sales. The rest of the team is simulated.

Creator, publishing and the buyers are private or invented, so a file of made-up sales
stands in for them. Scout never sees that file. It only sees the sales of what it picked.
"""
import json

from scout.demo import DATA, DemoAI
from scout.learn import WEEKS, Lessons, learn
from scout.budget import Limits
from scout.models import Creator, Market, Result
from scout.research import research
from scout.signals import MAKE

LIMITS = Limits(rounds=5, opens=15)


def load():
    market = Market.model_validate_json((DATA / "loop.json").read_text(encoding="utf-8"))
    return market, json.loads((DATA / "loop_sales.json").read_text(encoding="utf-8"))


def top_pick(run):
    return next((r for r in run["items"] if r["decision"] == MAKE), None)


def play(market, sales, rounds=6, learning=True, make_ai=DemoAI):
    creator = Creator(sample=True, can_make=["word-search"], history=[])
    out = []
    for number in range(1, rounds + 1):
        run = research(market, creator, make_ai, LIMITS, lessons=None if learning else Lessons())
        best = top_pick(run)
        if best is None:
            break
        first_guess = top_pick(research(market, creator, make_ai, LIMITS, lessons=Lessons())) if learning else best
        sold = sales[best["id"]]
        creator.history.append(Result(id=best["id"], name=best["name"], kind="themes", weeks_on_sale=WEEKS, sold=sold,
                                      points=best["points"], predicted=best["expected_sales"]))
        after = learn(creator.history if learning else [], "themes")
        out.append(dict(round=number, id=best["id"], name=best["name"], score=best["score"], points=best["points"],
                        predicted=best["expected_sales"], sold=sold, confidence=run["lessons"]["confidence"],
                        instead_of=first_guess["name"] if first_guess and first_guess["id"] != best["id"] else None,
                        worth=after.worth, learned=after.summary()))
    return out

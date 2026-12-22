"""Does learning help? Free, offline, and run on many invented markets with random buyer tastes.

python -m evals.loop
"""
from statistics import mean

from scout.demo import DemoAI
from scout.loop import play
from scout.models import Market
from tools.make_sample import loop_market, market, replies


def trial(seed, rounds=6):
    rows, sales = loop_market(seed, random_tastes=True)
    prepared = replies(rows)

    class AI(DemoAI):
        def __init__(self, budget):
            self.replies = prepared

    themes = Market(**market("themes", rows, seed))
    out = []
    for learning in (True, False):
        turns = play(themes, sales, rounds, learning, AI)
        out.append((sum(t["sold"] for t in turns), mean(abs(t["predicted"] - t["sold"]) for t in turns[3:]) if len(turns) > 3 else None, len(turns)))
    return out


def main(seeds=range(5000, 5300)):
    results = [trial(seed) for seed in seeds]
    yes, no = [r[0] for r in results], [r[1] for r in results]
    print(f"{len(results)} invented markets, up to 6 rounds each")
    print(f"Average sold: {mean(r[0] for r in yes):.0f} with learning, {mean(r[0] for r in no):.0f} without")
    print(f"Learning sold more in {sum(a[0] > b[0] for a, b in results)}, less in {sum(a[0] < b[0] for a, b in results)}, "
          f"the same in {sum(a[0] == b[0] for a, b in results)}")
    pairs = [(a[1], b[1]) for a, b in results if a[1] is not None and b[1] is not None]
    print(f"Average miss after round 3: {mean(a for a, _ in pairs):.1f} sales with learning, {mean(b for _, b in pairs):.1f} without")
    print(f"Average rounds played: {mean(r[2] for r in yes):.1f} with learning, {mean(r[2] for r in no):.1f} without")


if __name__ == "__main__":
    main()

"""Does Scout find the good ideas and avoid the traps?

python -m evals.run          free wiring check with prepared AI replies
python -m evals.run --live   the real test. This spends money
"""
import argparse
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from scout.__main__ import load
from scout.ai import BadReply, OpenAI
from scout.budget import Budget, Halt, Limits
from scout.demo import DATA, DemoAI
from scout.learn import Lessons
from scout.models import Creator, Market, Picks
from scout.research import research, scan
from scout.signals import MAKE, SKILL

ANSWERS = json.loads(Path(__file__).with_name("answers.json").read_text(encoding="utf-8"))


def grade(picked, answers):
    good = {k for k, v in answers.items() if v == "good"}
    trap = {k for k, v in answers.items() if v == "trap"}
    return dict(found=len(good & picked), good=len(good), trapped=len(trap & picked), traps=len(trap),
                other=len(picked - good - trap), picked=sorted(picked))


def popular(market, count):
    """The simplest rival: pick whatever sells most."""
    return {i.id for i in sorted(market.items, key=lambda i: -i.reviews_last_30_days)[:count]}


def one_shot(market, creator, limits):
    """The fair rival: the same model sees all the same data and main rules at once, with no loop or checks."""
    budget = Budget(limits)
    keep = ("id", "name", "trend", "recent_reviews", "top3_share", "newcomers", "profit", "price", "listings", "versions")
    rows = scan(market, Lessons())
    data = [dict({k: rows[i.id][k] for k in keep}, weekly_searches=i.weekly_searches, note=i.note,
                 reviews=[r.model_dump() for r in i.reviews]) for i in market.items]
    try:
        ids = OpenAI(budget).ask("one_shot", Picks, candidates=data, kind=market.kind, creator=creator.model_dump()).ids
    except (Halt, BadReply):
        return None, budget.spent
    return set(ids) & set(rows), budget.spent


def scout(market, creator, make_ai, limits):
    run = research(market, creator, make_ai, limits)
    picked = {r["id"] for r in run["items"] if r["decision"] in (MAKE, SKILL)}
    return (None if run["failed"] else picked), run["cost"]


def line(name, who, results, answers):
    """Add up repeated runs. A run that didn't finish finds nothing and is counted."""
    grades = [grade(r or set(), answers) for r in results]
    total = {k: sum(g[k] for g in grades) for k in ("found", "good", "trapped", "traps", "other")}
    return (f"| {name} | {who} | {total['found']} of {total['good']} | {total['trapped']} of {total['traps']} "
            f"| {total['other']} | {sum(r is None for r in results)} |")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--yes", action="store_true", help="confirm the spending")
    parser.add_argument("--repeat", type=int, choices=range(1, 6), default=3, help="how many times to run each live test")
    parser.add_argument("--budget", type=float, default=.45, help="estimated cost limit for each run")
    args = parser.parse_args()
    names = ["products", "themes", "holdout"] if args.live else ["products", "themes"]
    repeat = args.repeat if args.live else 1
    limits = Limits(budget=args.budget)
    if args.live and not args.yes:
        raise SystemExit(f"This makes real AI calls, with a limit of ${2 * len(names) * repeat * args.budget:.2f} "
                         "in estimated costs. Add --yes to start.")
    creator = load(Creator, DATA / "creator.json")
    markets = {name: load(Market, DATA / f"{name}.json") for name in names}
    rows, spent = [], 0.0
    with ThreadPoolExecutor(max_workers=6) as pool:
        ours = {n: [pool.submit(scout, markets[n], creator, OpenAI if args.live else DemoAI, limits) for _ in range(repeat)] for n in names}
        rival = {n: [pool.submit(one_shot, markets[n], creator, limits) for _ in range(repeat)] for n in names} if args.live else {}
        for name in names:
            answers = ANSWERS[name]
            for who, jobs in (("Scout", ours), ("Same AI, one question", rival)):
                if name in jobs:
                    done = [j.result() for j in jobs[name]]
                    spent += sum(cost for _, cost in done)
                    rows.append(line(name, who, [picked for picked, _ in done], answers))
            count = sum(v == "good" for v in answers.values())
            rows.append(line(name, "Pick the bestsellers", [popular(markets[name], count)] * repeat, answers))
    table = "\n".join(["| Market | Who chose | Good ideas found | Traps picked | Weak ideas picked | Didn't finish |",
                       "|---|---|---|---|---|---|", *rows])
    print("\n" + table)
    if args.live:
        page = (f"# Live test results\n\nEvery market is invented. Each test ran {repeat} times, and the numbers are totals. "
                f"Estimated cost ${spent:.2f}.\n\n{table}\n")
        Path("evals/RESULTS.md").write_text(page, encoding="utf-8")
        print(f"\nAbout ${spent:.2f}. Saved evals/RESULTS.md")
    else:
        print("\nThis only checks the rules and plumbing. The AI replies were prepared in advance.")


if __name__ == "__main__":
    main()

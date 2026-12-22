"""python -m scout products --demo   or   python -m scout themes --demo"""
import argparse
import json
from pathlib import Path

from scout.demo import DATA, DemoAI
from scout.models import Creator, Market
from scout.loop import load as load_loop, play
from scout.report import render, render_loop
from scout.research import research


def load(schema, path):
    return schema.model_validate_json(Path(path).read_text(encoding="utf-8"))


def save(run, folder, demo=False):
    folder.mkdir(parents=True, exist_ok=True)
    page = folder / f"{run['made'].replace(':', '')[:17]}-{run['kind']}.html"
    page.with_suffix(".json").write_text(json.dumps(run, indent=2, ensure_ascii=False), encoding="utf-8")
    page.write_text(render(run, demo), encoding="utf-8")
    return page


def show_loop(folder):
    market, sales = load_loop()
    rounds = play(market, sales)
    without = play(market, sales, learning=False)
    print("Simulated sales. Every theme and number is invented.\n")
    for r in rounds:
        print(f"Round {r['round']}: {r['name']}. Expected {r['predicted']}, sold {r['sold']}."
              + (f" Before learning, it would have picked {r['instead_of']}." if r["instead_of"] else ""))
        print("         " + (". ".join(r["learned"]) or "No change yet") + ".")
    print(f"\nTotal sold: {sum(r['sold'] for r in rounds)}. Without learning: {sum(r['sold'] for r in without)}.")
    folder.mkdir(parents=True, exist_ok=True)
    page = folder / "loop.html"
    page.write_text(render_loop(rounds, without), encoding="utf-8")
    print(f"Report: {page.resolve()}")


def main():
    parser = argparse.ArgumentParser(prog="scout", description="Find products worth making.")
    parser.add_argument("mode", choices=("products", "themes", "loop"),
                        help="products: what to make. themes: which version comes next. loop: watch Scout learn from sales")
    parser.add_argument("--demo", action="store_true", help="use prepared AI replies, with no key or cost")
    parser.add_argument("--market", type=Path, help="your own market data file")
    parser.add_argument("--creator", type=Path, default=DATA / "creator.json", help="what Creator can make, and past results")
    parser.add_argument("--out", type=Path, default=Path("runs"))
    args = parser.parse_args()
    if args.mode == "loop":
        if not args.demo or args.market:
            parser.error("the loop only runs as a demo: python -m scout loop --demo")
        return show_loop(args.out)
    if args.demo and args.market:
        parser.error("the demo only works with the sample market")
    try:
        market = load(Market, args.market or DATA / f"{args.mode}.json")
        creator = load(Creator, args.creator)
    except (OSError, ValueError) as exc:
        parser.error(f"couldn't read the data ({type(exc).__name__})")
    if market.kind != args.mode:
        parser.error(f"that file holds {market.kind}, not {args.mode}")
    if args.demo:
        make_ai = DemoAI
    else:
        from scout.ai import OpenAI as make_ai
    run = research(market, creator, make_ai, note=lambda text: print("  " + text, flush=True))
    print()
    for r in run["items"]:
        print(f"{r['score']:>3}  {r['decision']:<18} {r['name']}: {r['reason']}")
    if run["failed"]:
        print(f"\nIncomplete: {run['stopped']}.")
    print(f"\nAbout ${run['cost']:.2f}. Report: {save(run, args.out, args.demo).resolve()}")


if __name__ == "__main__":
    main()

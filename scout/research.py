"""The research loop: scan, open, read, choose what to open next, challenge, decide."""
import re
from datetime import datetime, timezone

from scout import signals as s
from scout.ai import BadReply
from scout.budget import Budget, Halt, Limits
from scout.learn import learn
from scout.models import Assessments, Brief, Doubts, Next


def flat(text):
    return re.sub(r"\s+", " ", text.replace("’", "'").replace("“", '"').replace("”", '"')).strip()


def verified(complaints, item):
    """Keep one complaint per review, and only if its words are really in that review."""
    texts = {r.id: flat(r.text) for r in item.reviews}
    kept, rejected = {}, 0
    for c in complaints:
        quote = flat(c.quote).strip('"')
        if len(quote.split()) >= 2 and quote in texts.get(c.review_id, ""):
            kept.setdefault(c.review_id, quote)
        else:
            rejected += 1
    return [dict(review_id=k, quote=q) for k, q in kept.items()], rejected


def numbers(row):
    return {k: row[k] for k in ("id", "name", "trend", "recent_reviews", "top3_share", "newcomers", "profit",
                                "price", "listings", "versions", "score")}


def refresh(row, item, lessons):
    row["points"] = s.points(item, row["trend"], len(row["look"]["complaints"]) if row["look"] else 0)
    row["score"], row["expected_sales"] = lessons.score(row["points"]), lessons.expect(row["points"])


def scan(market, lessons):
    rows = {}
    for item in market.items:
        row = dict(id=item.id, name=item.name, trend=s.trend(item.weekly_searches), recent_reviews=item.reviews_last_30_days,
                   top3_share=item.top3_share, newcomers=item.newcomers_in_top20, profit=item.profit_per_sale,
                   price=item.typical_price, listings=item.competing_listings, versions=item.possible_versions,
                   weekly_searches=item.weekly_searches, look=None, doubt=None)
        refresh(row, item, lessons)
        rows[item.id] = row
    return rows


def settle(run, rows, items, past, creator):
    fatal = lambda row: bool(row["doubt"]) and row["doubt"]["severity"] == "fatal"
    for key, row in rows.items():
        row["decision"], row["reason"] = s.decide(items[key], row["trend"], row["score"], row["look"], past.get(key),
                                                  run["kind"], creator.can_make, fatal(row))
    order = {s.MAKE: 0, s.SKILL: 0, s.WATCH: 1, s.SKIP: 2}
    run["items"] = sorted(rows.values(), key=lambda r: (order[r["decision"]], -r["score"]))


def open_items(run, ai, keys, rows, items, lessons, note):
    note("Opening " + ", ".join(rows[k]["name"] for k in keys))
    replies = ai.ask("assess", Assessments, candidates=[
        dict(numbers(rows[k]), note=items[k].note, reviews=[r.model_dump() for r in items[k].reviews]) for k in keys])
    for reply in replies.items:
        if reply.id not in keys or rows[reply.id]["look"]:
            continue
        kept, rejected = verified(reply.complaints, items[reply.id])
        run["rejected_quotes"] += rejected
        rows[reply.id]["look"] = dict(reply.model_dump(exclude={"id", "complaints"}), complaints=kept)
        refresh(rows[reply.id], items[reply.id], lessons)


def research(market, creator, make_ai, limits=Limits(), note=lambda text: None, lessons=None):
    budget = Budget(limits)
    ai = make_ai(budget)
    items = {i.id: i for i in market.items}
    past = {r.id: r for r in creator.history if r.kind == market.kind}
    lessons = lessons or learn(creator.history, market.kind)
    rows = scan(market, lessons)
    run = dict(kind=market.kind, sample=market.sample, data_until=market.last_week, failed=False,
               made=datetime.now(timezone.utc).isoformat(timespec="seconds"), rounds=[], rejected_quotes=0, brief=None, stopped="",
               lessons=dict(results=lessons.results, confidence=lessons.confidence, worth=lessons.worth, learned=lessons.summary()))
    note(f"Scanning {len(items)} candidates")

    def closed():
        """Candidates still worth opening. Clear rejections aren't worth paying to read."""
        return [k for k, r in sorted(rows.items(), key=lambda kv: -kv[1]["score"])
                if not r["look"] and s.decide(items[k], r["trend"], 100, None, past.get(k), market.kind, creator.can_make)[1]
                == "Not examined closely this time."]

    try:
        opened = 0
        while not run["stopped"]:
            left = closed()
            room = min(3, limits.opens - opened)
            if not left:
                run["stopped"] = "every realistic candidate was examined"
            elif not room or len(run["rounds"]) >= limits.rounds:
                run["stopped"] = "it used all its lookups"
            if run["stopped"]:
                break
            if not run["rounds"]:
                keys, why = left[:room], "Best numbers in the first scan"
            else:
                reply = ai.ask("choose", Next, unopened=[numbers(rows[k]) for k in left],
                               opened=[dict(numbers(r), risk=r["look"]["why"]) for r in rows.values() if r["look"]],
                               past_results=[r.model_dump(exclude={"points"}) for r in past.values()], lessons=lessons.summary(), lookups_left=limits.opens - opened)
                keys, why = [k for k in dict.fromkeys(reply.open) if k in left][:room], reply.reason
                if not keys:
                    run["stopped"] = "nothing else looked worth opening"
                    break
            run["rounds"].append(dict(opened=[rows[k]["name"] for k in keys], why=why))
            opened += len(keys)
            open_items(run, ai, keys, rows, items, lessons, note)

        settle(run, rows, items, past, creator)
        picks = [r for r in run["items"] if r["decision"] in (s.MAKE, s.SKILL)]
        if picks:
            note("Arguing against its own picks")
            reply = ai.ask("challenge", Doubts, picks=[dict(numbers(r), look=r["look"]) for r in picks])
            for doubt in reply.items:
                if doubt.id in {r["id"] for r in picks}:
                    rows[doubt.id]["doubt"] = doubt.model_dump(exclude={"id"})
            settle(run, rows, items, past, creator)
        best = next((r for r in run["items"] if r["decision"] in (s.MAKE, s.SKILL)), None)
        if best:
            note("Writing a brief for the top pick")
            brief = ai.ask("brief", Brief, pick=dict(numbers(best), look=best["look"], doubt=best["doubt"]), kind=market.kind)
            run["brief"] = dict(brief.model_dump(), for_id=best["id"], status="Waiting for a person to approve",
                                prediction=dict(sales=best["expected_sales"], weeks=8, points=best["points"], confidence=lessons.confidence))
    except (Halt, BadReply) as exc:
        run["stopped"], run["failed"] = str(exc), True
        settle(run, rows, items, past, creator)
    run.update(cost=round(budget.spent, 4), seconds=round(budget.clock() - budget.started, 1), calls=budget.calls)
    return run

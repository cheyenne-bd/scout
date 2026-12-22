"""Offline tests. No network, no key, no cost."""
import json
import random
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace as NS

from evals.run import grade
from scout import signals as s
from scout.__main__ import load, save
from scout.ai import BadReply, OpenAI
from scout.budget import Budget, Halt, Limits
from scout.demo import BRIEFS, DATA, DemoAI
from scout.learn import MOST, START, Lessons, learn
from scout.loop import load as load_loop, play
from scout.models import Complaint, Creator, Doubt, Doubts, Market, Next, Result
from scout.report import render, render_loop
from scout.research import research, verified
from tools.make_sample import searches

CREATOR = load(Creator, DATA / "creator.json")


def market(name="themes"):
    return load(Market, DATA / f"{name}.json")


def run(name="themes", ai=DemoAI, **kwargs):
    return research(market(name), CREATOR, ai, **kwargs)


def decisions(result):
    return {r["id"]: r["decision"] for r in result["items"]}


class Trends(unittest.TestCase):
    def test_shapes_across_many_random_markets(self):
        names = {"rising": "rising", "steady": "steady", "falling": "falling", "seasonal": "seasonal peak", "spike": "sudden spike"}
        for shape, expected in names.items():
            right = sum(s.trend(searches(random.Random(seed), shape, base))["name"] == expected
                        for seed in range(200) for base in (40, 500, 5000))
            self.assertGreaterEqual(right / 600, .97, shape)

    def test_empty_history_is_safe(self):
        self.assertEqual(s.trend([0] * 72)["name"], "falling")


class Decisions(unittest.TestCase):
    def test_products(self):
        d = decisions(run("products"))
        self.assertEqual({k for k, v in d.items() if v == s.MAKE}, {"word-search"})
        self.assertEqual({k for k, v in d.items() if v == s.SKILL}, {"logic-kids", "budget-sheet"})

    def test_traps_and_history(self):
        d = decisions(run())
        self.assertEqual({k for k, v in d.items() if v == s.MAKE}, {"garden-birds", "classic-cars", "knitting"})
        self.assertEqual((d["galaxy-otters"], d["christmas"], d["moon-dance"], d["general-large"]), (s.SKIP, s.WATCH, s.WATCH, s.SKIP))
        self.assertEqual((d["ocean"], d["houseplants"]), (s.WATCH, s.SKIP))

    def test_new_skill_needs_many_versions(self):
        self.assertEqual(decisions(run("products"))["menu-template"], s.WATCH)

    def test_fatal_doubt_blocks_the_pick(self):
        class AI(DemoAI):
            def ask(self, step, schema, **data):
                if step == "challenge":
                    return Doubts(items=[Doubt(id="garden-birds", doubt="No", severity="fatal")])
                if step == "brief":
                    return BRIEFS["garden-birds"]
                return super().ask(step, schema, **data)
        result = run(ai=AI)
        self.assertEqual(decisions(result)["garden-birds"], s.WATCH)
        self.assertEqual(result["brief"]["for_id"], "classic-cars")

    def test_brief_waits_for_a_person(self):
        self.assertIn("person to approve", run()["brief"]["status"])


class Learning(unittest.TestCase):
    def result(self, sold, **change):
        points = {"People are buying": 8, "Interest is growing": 20, "Room for a newcomer": 6, "Profit per sale": 6, "A problem to fix": 5}
        return Result(**{**dict(id="x", name="X", kind="themes", weeks_on_sale=8, sold=sold, points=points), **change})

    def test_moves_toward_the_evidence(self):
        low, high = learn([self.result(1)] * 3, "themes"), learn([self.result(60)] * 3, "themes")
        self.assertLess(low.worth["Interest is growing"], START["Interest is growing"])
        self.assertGreater(high.worth["Interest is growing"], START["Interest is growing"])
        self.assertTrue(all(v >= 0 for v in learn([self.result(0)] * 50, "themes").worth.values()))

    def test_one_result_moves_less_than_many(self):
        shift = lambda n: START["Interest is growing"] - learn([self.result(1)] * n, "themes").worth["Interest is growing"]
        self.assertLess(shift(1), shift(6))

    def test_ignores_results_it_cannot_use(self):
        history = [self.result(1, points=None), self.result(1, weeks_on_sale=3), self.result(1, kind="products"), self.result(1, points={"Other": 1})]
        self.assertEqual(learn(history, "themes"), Lessons())

    def test_starts_from_the_original_points(self):
        self.assertEqual(Lessons().score({k: v for k, v in MOST.items()}), 100)
        self.assertEqual(Lessons().confidence, "Still guessing")

    def test_lessons_cannot_override_a_rule(self):
        keen = Lessons({k: 500 for k in MOST}, 50)
        result = research(market(), CREATOR, DemoAI, lessons=keen)
        self.assertEqual(decisions(result)["galaxy-otters"], s.SKIP)

    def test_loop_changes_its_mind_and_never_repeats(self):
        turns = play(*load_loop())
        self.assertEqual(len({t["id"] for t in turns}), 6)
        self.assertTrue(any(t["instead_of"] for t in turns))
        self.assertIn("Simulation", render_loop(turns, turns))

    def test_scout_code_never_reads_the_hidden_sales(self):
        for name in ("research", "learn", "signals", "demo", "ai"):
            self.assertNotIn("loop_sales", (DATA.parent / "scout" / f"{name}.py").read_text())


class Evidence(unittest.TestCase):
    def test_invented_and_repeated_quotes(self):
        item = next(i for i in market().items if i.id == "garden-birds")
        kept, rejected = verified([Complaint(review_id="garden-birds-r1", quote="the print is far too small"),
                                   Complaint(review_id="garden-birds-r1", quote="too small for my mother"),
                                   Complaint(review_id="garden-birds-r1", quote="the cover fell off"),
                                   Complaint(review_id="missing", quote="the print is far too small")], item)
        self.assertEqual((len(kept), rejected), (1, 2))
        self.assertEqual(run()["rejected_quotes"], 1)

    def test_answers_never_reach_scout(self):
        for name in ("themes", "products", "holdout"):
            self.assertNotIn('"trap"', (DATA / f"{name}.json").read_text())


class Loop(unittest.TestCase):
    def test_unknown_and_repeat_choices_are_ignored(self):
        class AI(DemoAI):
            def ask(self, step, schema, **data):
                return Next(open=["nonsense"], reason="r") if step == "choose" else super().ask(step, schema, **data)
        result = run(ai=AI)
        self.assertEqual((len(result["rounds"]), result["stopped"]), (1, "nothing else looked worth opening"))

    def test_lookup_limit(self):
        result = run(limits=Limits(opens=2))
        self.assertEqual(sum(r["look"] is not None for r in result["items"]), 2)

    def test_failure_is_labelled_incomplete(self):
        class AI(DemoAI):
            def ask(self, step, schema, **data):
                if step == "assess":
                    raise BadReply("the AI service had a problem")
                return super().ask(step, schema, **data)
        result = run(ai=AI)
        self.assertTrue(result["failed"])
        self.assertNotIn(s.MAKE, decisions(result).values())
        self.assertIn("incomplete", render(result))


class Money(unittest.TestCase):
    def test_limits(self):
        budget = Budget(Limits(budget=.02))
        with self.assertRaises(Halt):
            budget.reserve(1000, 5000)
        self.assertEqual(budget.spent, 0)
        with self.assertRaises(ValueError):
            Limits(budget=50)

    def test_time(self):
        now = [0]
        budget = Budget(Limits(seconds=5), lambda: now[0])
        now[0] = 6
        with self.assertRaises(Halt):
            budget.time_left()


class Provider(unittest.TestCase):
    def ai(self, text="{}", status="completed", error=None):
        def create(**kwargs):
            if error:
                raise error
            return NS(status=status, output_text=text, usage=NS(input_tokens=1000, output_tokens=100))
        return OpenAI(Budget(Limits()), NS(responses=NS(create=create)))

    def test_good_reply_and_cost(self):
        ai = self.ai('{"open":["a"],"reason":"r"}')
        self.assertEqual(ai.ask("choose", Next).open, ["a"])
        self.assertAlmostEqual(ai.budget.spent, .014)

    def test_bad_replies(self):
        for ai in (self.ai(), self.ai(status="incomplete"), self.ai(error=RuntimeError("secret detail"))):
            with self.assertRaises(BadReply) as caught:
                ai.ask("choose", Next)
            self.assertNotIn("secret", str(caught.exception))


class Output(unittest.TestCase):
    def test_text_cannot_become_code(self):
        result = run()
        result["items"][0].update(name="<script>alert(1)</script>")
        self.assertNotIn("<script>", render(result))

    def test_labels_and_saving(self):
        result = run()
        page = render(result, demo=True)
        self.assertIn("is invented", page)
        self.assertIn("prepared in advance", page)
        with tempfile.TemporaryDirectory() as folder:
            self.assertEqual(json.loads(save(result, Path(folder)).with_suffix(".json").read_text())["kind"], "themes")

    def test_grade(self):
        g = grade({"a", "b", "c"}, {"a": "good", "b": "trap", "c": "weak", "d": "good"})
        self.assertEqual((g["found"], g["good"], g["trapped"], g["other"]), (1, 2, 1, 1))


if __name__ == "__main__":
    unittest.main()

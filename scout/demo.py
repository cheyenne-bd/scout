"""Replays prepared replies, so anyone can see the loop without a key. The rules and checks still run for real."""
import json
from pathlib import Path

from scout.models import Assessment, Assessments, Brief, Doubt, Doubts, Next

DATA = Path(__file__).parents[1] / "data"

BRIEFS = {
    "garden-birds": Brief(working_title="Garden Birds in Large Print", audience="Older bird lovers, and the people buying them gifts",
                          promise="Easy-to-read puzzles with new birds on every page",
                          must_have=["Much larger letters", "A different set of birds in every puzzle", "No repeated word lists"],
                          avoid=["Copying the small print of current books", "Making a second volume before this one sells"]),
    "logic-kids": Brief(working_title="One Step Harder", audience="Parents of children who like puzzles but give up when they get stuck",
                        promise="Logic puzzles that get harder gently, each with one checked answer",
                        must_have=["Difficulty that rises in small steps", "Code that proves each puzzle has one answer", "A small test book before teaching Creator the skill"],
                        avoid=["Sudden jumps in difficulty", "Building a whole series before one book sells"]),
}


class DemoAI:
    def __init__(self, budget):
        self.replies = json.loads((DATA / "demo_replies.json").read_text(encoding="utf-8"))

    def ask(self, step, schema, **data):
        if step == "choose":
            best = sorted(data["unopened"], key=lambda r: (r["trend"]["name"] != "rising", -r["score"]))
            return Next(open=[r["id"] for r in best[:3]], reason="Rising interest first, then the strongest numbers")
        if step == "assess":
            looks = [json.loads(json.dumps(self.replies[c["id"]])) for c in data["candidates"]]
            for look in looks:  # An invented quote, so the check has something to catch.
                if look["id"] in ("garden-birds", "logic-kids"):
                    look["complaints"].append({"review_id": look["id"] + "-r1", "quote": "I would pay double for a better one"})
            return Assessments(items=[Assessment(**look) for look in looks])
        if step == "challenge":
            return Doubts(items=[Doubt(id=p["id"], severity="minor", doubt=f"Only a few reviews were read, and {p['listings']} other "
                                       "listings already compete for the same buyers.") for p in data["picks"]])
        pick = data["pick"]
        return BRIEFS.get(pick["id"]) or Brief(
            working_title=pick["name"], audience="People who enjoy this theme", promise=pick["look"]["angle"],
            must_have=[pick["look"]["angle"]], avoid=["Repeating the problems buyers already complain about"])

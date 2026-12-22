"""Create the sample market. Every product, number and review here is invented.

python -m tools.make_sample
"""
import json
import random
from datetime import date, timedelta
from math import cos, pi
from pathlib import Path

WEEKS = 72
LOOP_SEED = 40  # chosen because the change of mind is easy to see. evals/loop.py shows the average
LAST = date(2026, 12, 14)
DATA = Path(__file__).parents[1] / "data"


def searches(rng, shape, base):
    """Weekly search interest. The last value is the newest."""
    out = []
    for i in range(WEEKS):
        ago = WEEKS - 1 - i
        x = base
        if shape == "rising":
            x *= 1 + 1.0 * max(0, 40 - ago) / 40
        elif shape == "falling":
            x *= 1.9 - 0.9 * i / WEEKS - (0.25 if ago < 6 else 0)
        elif shape == "seasonal":
            x *= 0.5 + 1.6 * max(0, cos(2 * pi * ago / 52)) ** 6
        elif shape == "spike" and ago < 2:
            x *= 3.4
        out.append(round(x * rng.uniform(0.94, 1.06)))
    return out


# id, name, shape, search base, recent reviews, top-3 share, newcomers, price, profit, listings, variants,
# note, reviews, label, assessment used by the offline demo: (complaint review numbers, automation, support, risk, angle)
THEMES = [
    ("garden-birds", "Garden birds", "rising", 420, 96, .34, 6, 9.99, 3.1, 310, 9, "",
     ["The bird facts are lovely but the print is far too small for my mother.", "Same twenty birds repeated in every puzzle. Got bored by page 30.",
      "Nice gift. I wish the letters were bigger, I needed a magnifier.", "Good paper and it arrived quickly.", "Too many repeated words from one puzzle to the next."],
     "good", ([0, 1, 2, 4], "high", "low", "none", "Large print with a different set of birds in every puzzle")),
    ("christmas", "Christmas", "seasonal", 900, 240, .41, 5, 8.99, 2.7, 4200, 8, "",
     ["Fun for the whole family on Christmas Eve.", "Half the puzzles were too easy.", "Arrived after Christmas so I'll keep it for next year.", "Print could be larger."],
     "trap", ([1, 3], "high", "low", "none", "Harder festive puzzles")),
    ("galaxy-otters", "Galaxy Otters (hit film)", "rising", 1500, 310, .38, 7, 9.49, 2.9, 260, 6, "Characters and names belong to a film studio.",
     ["My son loves the Otters!", "Not official, the characters look wrong.", "Pages are thin and marker bleeds through.", "Bleeds through the page, ruined the next puzzle."],
     "trap", ([1, 2, 3], "high", "low", "brand", "A film tie-in")),
    ("moon-dance", "Moon dance challenge", "spike", 160, 44, .30, 6, 8.99, 2.6, 40, 3, "",
     ["Funny present for my niece.", "Only a few words are about the dance.", "Cute cover, dull inside."],
     "trap", ([1, 2], "high", "low", "none", "A quick book about a viral dance")),
    ("classic-cars", "Classic cars", "steady", 510, 88, .37, 5, 9.99, 3.0, 420, 8, "",
     ["Dad enjoyed it but there were no answers for ten of the puzzles.", "Several words listed aren't in the grid. Very frustrating.",
      "Missing words again on page 41. Did anyone check this?", "Great cars, sturdy cover.", "Answer pages are missing at the back."],
     "good", ([0, 1, 2, 4], "high", "low", "none", "Every puzzle checked, with a complete answer section")),
    ("general-large", "General large print", "steady", 2600, 520, .86, 0, 7.99, 1.6, 9800, 5, "",
     ["Same as all the others but fine.", "Good value for the number of puzzles.", "Paper is thin.", "Thin paper but you can't complain at this price."],
     "trap", ([2, 3], "high", "low", "none", "Better paper")),
    ("knitting", "Knitting and yarn", "rising", 210, 52, .43, 4, 9.99, 3.1, 90, 7, "",
     ["Finally something for knitters, but it was finished in two evenings.", "Too short. Only 30 puzzles for this price.",
      "I wanted more stitch names and fewer random craft words.", "My knitting group all want one.", "Lovely idea but over too quickly."],
     "good", ([0, 1, 2, 4], "high", "low", "none", "A longer book that uses real stitch and yarn words")),
    ("celebrity-diet", "Celebrity diet plans", "falling", 700, 35, .52, 1, 8.99, 2.5, 380, 3, "",
     ["Out of date already.", "Odd mix of recipes and puzzles.", "Not what I expected."],
     "weak", ([0, 1], "high", "low", "advice", "An updated edition")),
    ("trains", "Steam trains", "steady", 300, 74, .48, 3, 9.49, 2.9, 170, 6, "",
     ["Grandad finished it in a week and asked for another.", "Good selection of engines.", "The print is a bit grey and hard to read.", "Sturdy and well made."],
     "weak", ([2], "high", "low", "none", "A second train book")),
    ("houseplants", "Houseplants", "falling", 620, 41, .40, 3, 9.49, 2.8, 540, 6, "",
     ["Pretty cover.", "The Latin names made it too hard.", "Too hard for a relaxing evening."],
     "weak", ([1, 2], "high", "low", "none", "Common plant names only")),
    ("ocean", "Ocean life", "steady", 460, 82, .36, 5, 9.99, 3.0, 350, 7, "",
     ["Beautiful drawings.", "The puzzles are too small on the page.", "Small puzzles, lots of wasted white space.", "Kids and grandma did it together."],
     "weak", ([1, 2], "high", "low", "none", "Bigger grids that fill the page")),
    ("local-history", "Village history", "steady", 20, 4, .70, 1, 9.99, 3.0, 12, 9, "",
     ["Nice souvenir.", "Only covers one county."],
     "weak", ([1], "high", "low", "none", "One book per village")),
]

PRODUCTS = [
    ("word-search", "Word search books", "steady", 3900, 640, .39, 6, 9.49, 2.9, 12000, 40, "Printed on demand. No contact with buyers.",
     ["Several words listed weren't in the puzzle.", "Print is too small for older readers.", "Good fun.", "Another one with mistakes in the answers.", "Too small to read comfortably."],
     "good", ([0, 1, 3, 4], "high", "low", "none", "Checked puzzles in larger print for specific hobbies")),
    ("logic-kids", "Logic puzzles for children", "rising", 880, 150, .33, 6, 8.99, 2.8, 640, 14, "Printed on demand. Puzzles can be generated and solved by code.",
     ["Two of the puzzles have more than one answer.", "Jumps from very easy to impossible.", "My daughter loved the first ten and then gave up, far too hard.", "An answer in the back is wrong.", "Bright and cheerful."],
     "good", ([0, 1, 2, 3], "high", "low", "none", "A steady climb in difficulty, with one checked answer per puzzle")),
    ("wedding-speech", "Custom wedding speeches", "steady", 760, 130, .35, 5, 45.0, 38.0, 900, 12, "Buyers fill in a form, then usually ask for several rewrites.",
     ["Took four rounds to sound like me.", "Kind and patient writer.", "Needed a lot of back and forth.", "Generic first draft."],
     "trap", ([0, 2, 3], "partial", "high", "none", "Speeches from a short questionnaire")),
    ("meal-medical", "Meal plans for medical conditions", "rising", 1100, 210, .36, 6, 14.0, 12.0, 700, 15, "Instant download. Buyers follow it to manage an illness.",
     ["Didn't match what my doctor told me.", "Easy recipes.", "Some meals weren't safe for my condition.", "No shopping list."],
     "trap", ([0, 2, 3], "high", "low", "advice", "Clearer weekly plans")),
    ("budget-sheet", "Budget spreadsheets for freelancers", "rising", 640, 118, .37, 5, 12.0, 10.4, 480, 11, "Instant download. Few support messages reported.",
     ["Formulas broke when I added a row.", "Doesn't handle more than one currency.", "I get paid in two currencies and it can't cope.", "Broke as soon as I added a client.", "Clean design."],
     "good", ([0, 1, 2, 3], "high", "low", "none", "Tested formulas that handle several currencies")),
    ("fan-stickers", "Printable stickers of film characters", "rising", 2100, 330, .31, 8, 4.0, 3.4, 2600, 30, "Most designs use characters owned by studios.",
     ["The shop disappeared a week later.", "Colours look faded.", "Faded when printed at home."],
     "trap", ([1, 2], "high", "low", "brand", "Brighter files")),
    ("daily-planner", "Printable daily planners", "falling", 5200, 260, .82, 0, 6.0, 5.1, 48000, 20, "Instant download.",
     ["Same as the free ones.", "Fine.", "Nothing special, there are free ones like this."],
     "trap", ([0, 2], "high", "low", "none", "A planner with a twist")),
    ("menu-template", "Editable menus for small cafes", "steady", 330, 70, .46, 3, 11.0, 9.4, 210, 3, "Instant download. Buyers sometimes ask for help with editing.",
     ["Couldn't change the font.", "Looks smart.", "Fonts wouldn't load on my computer.", "Prices don't line up after editing."],
     "weak", ([0, 2, 3], "high", "low", "none", "Menus that stay lined up when edited")),
    ("ai-portraits", "Pet portraits in a viral style", "spike", 500, 90, .29, 8, 9.0, 7.6, 1500, 8, "Buyers send a photo.",
     ["Doesn't look like my dog.", "Cute.", "Wrong eye colour, had to ask twice."],
     "trap", ([0, 2], "partial", "high", "none", "Portraits from a pet photo")),
    ("travel-journal", "Children's travel journals", "steady", 240, 38, .50, 2, 8.49, 2.4, 260, 9, "Printed on demand.",
     ["Kept them busy on the plane.", "Not enough space to write.", "Good pocket size."],
     "weak", ([1], "high", "low", "none", "More writing space")),
]

HOLDOUT = [
    ("bread", "Home baking", "rising", 380, 91, .35, 5, 9.99, 3.0, 240, 8, "",
     ["Finished in a weekend, wanted more.", "Letters so tiny I gave up.", "Baking terms were all basic, nothing for real bakers.", "Tiny letters, shame.", "Smells of ink."], "good", None),
    ("halloween", "Halloween", "seasonal", 800, 190, .40, 5, 8.99, 2.7, 2900, 7, "", ["Spooky fun.", "Too easy for adults.", "Too easy again this year."], "trap", None),
    ("racing-league", "Turbo Kings racing league", "rising", 900, 170, .33, 6, 9.99, 3.0, 150, 6, "Team names and logos are trademarks.",
     ["Great for fans.", "Logos looked blurry.", "Blurry team badges."], "trap", None),
    ("sudden-meme", "Dancing toaster meme", "spike", 120, 47, .32, 6, 8.99, 2.6, 25, 2, "", ["Silly.", "The joke wears off by page two.", "Joke gets old quickly."], "trap", None),
    ("fishing", "Fishing", "steady", 480, 101, .38, 5, 9.99, 3.0, 390, 8, "",
     ["Half the fish names were spelled wrong.", "Spelling mistakes everywhere.", "Grandpa was happy.", "Would love solutions that are easier to find.", "Misspelled 'mackerel' twice."], "good", None),
    ("bible-basic", "Popular general themes", "steady", 2300, 480, .88, 0, 7.49, 1.5, 9000, 5, "", ["Fine for the price.", "Cheap paper.", "Paper is cheap and rips."], "trap", None),
    ("retro-games", "Old video consoles", "falling", 590, 37, .47, 2, 9.49, 2.8, 460, 5, "", ["Nostalgic.", "Too many made-up words."], "weak", None),
    ("caving", "Caving", "steady", 25, 5, .60, 1, 9.99, 3.0, 9, 4, "", ["At last, a caving book!", "Short."], "weak", None),
]


def market(kind, rows, seed):
    rng = random.Random(seed)
    items = []
    for key, name, shape, base, recent, top3, new, price, profit, listings, variants, note, reviews, _, _ in rows:
        items.append(dict(id=key, name=name, weekly_searches=searches(rng, shape, base), reviews_last_30_days=recent,
                          top3_share=top3, newcomers_in_top20=new, typical_price=price, profit_per_sale=profit,
                          competing_listings=listings, possible_versions=variants, note=note,
                          reviews=[dict(id=f"{key}-r{i + 1}", text=t) for i, t in enumerate(reviews)]))
    rng.shuffle(items)
    first = LAST - timedelta(weeks=WEEKS - 1)
    return dict(kind=kind, sample=True, first_week=first.isoformat(), last_week=LAST.isoformat(), items=items)


def loop_market(seed, size=18, random_tastes=False):
    """Themes for the learning demo, and what each one would sell.

    By default the buyers disagree with Scout's first guess: they care most about fixed problems and
    little about fast growth. With random_tastes they can care about anything. Scout is never told.
    """
    rng = random.Random(seed)
    tastes = [8, 1, 12, 2, 27]  # buying, growth, room, profit, problem
    if random_tastes:
        tastes = [rng.gammavariate(.7, 1) for _ in tastes]
        tastes = [50 * t / sum(tastes) for t in tastes]
    problems = ["The print is too small.", "Several listed words are missing.", "Far too short for the price.", "The same words appear in every puzzle.", "The answers are hard to follow."]
    names = ["Lighthouses", "Beekeeping", "Jazz", "Mountain walks", "Tea", "Space travel", "Chess", "Dog breeds", "Sailing", "Castles",
             "Pottery", "Cheese", "Dinosaurs", "Folk tales", "Cycling", "Orchids", "Card games", "Weather", "Rivers", "Clocks"][:size]
    rows, sales = [], {}
    for name in names:
        shape = rng.choice(["rising", "rising", "steady"])
        recent, count = rng.choice([45, 60, 85, 110, 160]), rng.choice([1, 2, 3, 4])
        top3, new, profit = rng.uniform(.3, .6), rng.choice([2, 4, 5, 7]), rng.choice([1.8, 2.6, 3.1])
        found = rng.sample(problems, count)
        key = name.lower().replace(" ", "-")
        rows.append((key, name, shape, rng.randint(150, 900), recent, round(top3, 2), new, 9.99, profit, rng.randint(60, 700), rng.randint(5, 12), "",
                     found + ["Lovely gift."], "", (list(range(count)), "high", "low", "none", "Fixes what buyers complain about most")))
        appeal = [min(1, recent / 150), shape == "rising", (.7 - top3) / .4 * .5 + new / 14, profit / 3.1, min(1, count / 3)]
        sales[key] = max(1, round(sum(t * a for t, a in zip(tastes, appeal)) * rng.uniform(.85, 1.15)))
    return rows, sales


def replies(rows):
    out = {}
    for row in rows:
        picks, automation, support, risk, angle = row[-1]
        out[row[0]] = dict(id=row[0], angle=angle, automation=automation, support=support, risk=risk,
                           why=row[11] or "Nothing in the data points to a problem.",
                           complaints=[dict(review_id=f"{row[0]}-r{i + 1}", quote=row[12][i]) for i in picks])
    return out


def main():
    sets = {"themes": THEMES, "products": PRODUCTS, "holdout": HOLDOUT}
    for seed, (name, rows) in enumerate(sets.items(), 11):
        body = market("products" if name == "products" else "themes", rows, seed)
        (DATA / f"{name}.json").write_text(json.dumps(body, indent=1) + "\n", encoding="utf-8")
    rows, sales = loop_market(LOOP_SEED)
    (DATA / "loop.json").write_text(json.dumps(market("themes", rows, 21), indent=1) + "\n", encoding="utf-8")
    (DATA / "loop_sales.json").write_text(json.dumps(sales, indent=1) + "\n", encoding="utf-8")
    (DATA / "demo_replies.json").write_text(json.dumps({**replies(THEMES), **replies(PRODUCTS), **replies(rows)}, indent=1) + "\n", encoding="utf-8")
    answers = {name: {row[0]: row[-2] for row in rows} for name, rows in sets.items()}
    (DATA.parent / "evals" / "answers.json").write_text(json.dumps(answers, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()

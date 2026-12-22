"""Turn raw numbers into signals, points and decisions. No AI is used here."""
from statistics import mean

MAKE, SKILL, WATCH, SKIP = "Make now", "Worth a new skill", "Watch", "Skip"
PASS_MARK = 65
MIN_VERSIONS = 5


def trend(weeks):
    """Compare the last month with the months before it and with the same time last year."""
    now, before = mean(weeks[-4:]), max(1, mean(weeks[-16:-4]))
    last_year, before_last_year = max(1, mean(weeks[-56:-52])), max(1, mean(weeks[-68:-56]))
    growth, yearly = now / before - 1, now / last_year - 1
    if mean(weeks[-2:]) > 1.8 * before and mean(weeks[-4:-2]) < 1.2 * before:
        name = "sudden spike"
    elif growth > .25 and last_year / before_last_year - 1 > .25 and yearly < .25:
        name = "seasonal peak"
    elif growth > .05 and yearly > .15:
        name = "rising"
    elif yearly < -.25 or (growth < -.15 and yearly < -.05):
        name = "falling"
    else:
        name = "steady"
    return dict(name=name, vs_recent=round(growth * 100), vs_last_year=round(yearly * 100))


def step(value, *levels):
    return next((points for limit, points in levels if value >= limit), 0)


def points(item, moves, problems=0):
    """Out of 100. Recent reviews stand in for sales, which marketplaces rarely publish."""
    return {
        "People are buying": step(item.reviews_last_30_days, (150, 30), (80, 24), (40, 16), (15, 8)),
        "Interest is growing": {"rising": 20, "steady": 12, "seasonal peak": 4, "sudden spike": 3, "falling": 0}[moves["name"]],
        "Room for a newcomer": step(1 - item.top3_share, (.6, 10), (.35, 6)) + step(item.newcomers_in_top20, (5, 10), (2, 5)),
        "Profit per sale": step(item.profit_per_sale, (2.5, 10), (1.5, 6)),
        "A problem to fix": step(problems, (3, 20), (2, 14), (1, 5)),
    }


def decide(item, moves, score, look, past, kind, can_make, fatal=False):
    """Return a decision with its main reason. The first rule that applies wins."""
    if past:
        weeks, sold = past.weeks_on_sale, past.sold
        if weeks >= 8 and sold < 20:
            return SKIP, f"Already tried. It sold {sold} in {weeks} weeks."
        return WATCH, f"Already on sale, with {sold} sold in {weeks} weeks. Consider a second volume instead of repeating it."
    if item.top3_share >= .8 and item.newcomers_in_top20 == 0:
        return SKIP, "A few sellers own this market and no newcomer has broken in."
    if moves["name"] == "falling":
        return SKIP, "Interest is falling."
    if item.reviews_last_30_days < 15:
        return SKIP, "Too few signs that anyone is buying."
    if look is None:
        return WATCH, "Not examined closely this time."
    if look["risk"] == "brand":
        return SKIP, "It depends on names or characters that belong to someone else."
    if look["risk"] == "advice":
        return SKIP, "Bad advice here could hurt someone."
    if look["automation"] == "low" or look["support"] == "high":
        return SKIP, "It needs too much back-and-forth with buyers."
    if moves["name"] == "sudden spike":
        return WATCH, "The jump is only a couple of weeks old and may not last."
    if moves["name"] == "seasonal peak":
        return WATCH, "This happens every year. Prepare earlier for the next season."
    if look["risk"] == "other":
        return WATCH, "There is a risk a person should check first."
    if score < PASS_MARK:
        return WATCH, "Promising, but the evidence isn't strong enough yet."
    if fatal:
        return WATCH, "It scored well, but the final challenge found a serious problem."
    if kind == "themes" or item.id in can_make:
        return MAKE, "Real demand, room to enter and a clear problem to fix."
    if item.possible_versions >= MIN_VERSIONS:
        return SKILL, f"Strong demand, and one new skill could make about {item.possible_versions} versions."
    return WATCH, "Good demand, but too few versions to justify teaching Creator a new skill."

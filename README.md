# Scout

**Scout looks for products worth making, and explains why.**

![A Scout report made from invented sample data](docs/demo.png)

Before each product, Scout predicts how many it will sell. When the results arrive, it compares, learns and chooses again.

```mermaid
flowchart LR
    S["Scout finds and predicts"] --> P["A person approves"] --> C["Creator makes it"] --> M["It goes on sale"] --> R["Results come back"] --> S
```

Scout is one agent from AI Ventures, a private project where I'm building a small team of AI agents to find, make and test digital products. **Only Scout is public.** Here, invented sales stand in for the rest of the loop.

> **About the data:** everything in this repo is sample data. The products, numbers and reviews are invented. The private project is planned to use licensed market data, which couldn't be shared here. This repo shows how Scout decides, not proof that its picks will sell.

## Try it

You need Python 3.13. The demo is free, needs no AI key and works offline. Its AI replies were prepared in advance, but the scoring, checks and decisions run for real.

```sh
git clone https://github.com/cheyenne-bd/scout.git
cd scout
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m scout products --demo
python -m scout themes --demo
python -m scout loop --demo
```

To use real AI on the sample market, copy `.env.example` to `.env`, add an OpenAI API key and leave out `--demo` for `products` or `themes`. Each run has a limit of $1.50 in estimated costs.

## Two jobs

| | `products` | `themes` |
|---|---|---|
| **Question** | What should we make? | Which version should come next? |
| **How often** | Every month or two | Before each new product |
| **Possible answers** | Make now, worth a new skill, watch, skip | Make now, watch, skip |

Scout works with a second agent, Creator, which makes the products. Scout knows what Creator can already do. It only suggests teaching Creator a **new skill** when that skill could lead to several products, not just one.

## How it works

1. **Scan.** Code compares every candidate's searches with recent months and with last year.
2. **Open.** Scout reads the reviews of the most promising ones, then chooses what to open next.
3. **Check.** Code confirms that each complaint is really in the review it came from.
4. **Challenge.** Scout argues against its own picks.
5. **Decide.** Fixed [rules](scout/signals.py) make the final call. The top pick gets a draft brief, which waits for a person to approve it.

## How it learns

Scout starts with a guess about how many sales each good sign adds. For example, if buyers keep complaining that the print is too small, a book with bigger print has a reason to exist. Scout first guesses that fixing complaints like this can add up to 8 sales in eight weeks. Then it corrects the guess using what really sold.

`python -m scout loop --demo` plays six rounds. Scout never sees the sales of anything it didn't pick.

![Six rounds of Scout predicting, selling and learning, with invented data](docs/loop.png)

- **It says what it expects first**, so it can be wrong in a way you can measure.
- **It explains each lesson in plain words**, such as "Fixing what buyers complain about seems to add about 16 sales. The first guess was 8."
- **It learns slowly.** With fewer than five results, it says it's still guessing.
- **Lessons can't break the rules.** A word search about a hit film might sell very well, but the film's owner has the rights to its characters. Scout skips it, whatever the sales say.

Each brief includes its prediction. To teach Scout, add the prediction's `points` and the real sales to the history in a file like [creator.json](data/creator.json).

**Does learning help?** A little. In 300 invented markets with random buyer tastes, predictions were about 25% closer and sales rose by about 2%. Scout sold more in 86 markets, less in 18 and the same in 196. The demo market was chosen because the change of mind is easy to see. Run `python -m evals.loop` to repeat this for free.

## Choices worth explaining

- **Popular isn't the same as promising.** Scout looks for growth, room for a newcomer and a problem buyers keep mentioning.
- **It separates a trend from a moment.** Christmas and a two-week craze both look like growth. Scout tells them apart from a lasting rise.
- **Most ideas should lose.** It rejects ideas that use someone else's characters, could give harmful advice or need lots of contact with buyers.
- **It uses past results.** It won't suggest a theme that already failed, or repeat one that's already selling.
- **AI judges, code decides.** AI reads reviews and spots risks. The points and rules are in code, so you can see why an idea won. A wrong AI judgment can still lead to a wrong decision.

## How good is it?

I tested Scout with real AI on three invented markets, three times each. One of the markets isn't in the demo.

| Who chose | Good ideas found | Traps picked |
|---|---|---|
| Scout | 24 of 24 | 0 of 39 |
| The same AI, asked one question | 24 of 24 | 0 of 39 |
| Pick the bestsellers | 3 of 24 | 21 of 39 |

**Scout beat picking what's popular, but tied with one well-written question.** That question included Scout's trend calculations and main rules. So on small markets the value seems to come from those, not from the extra research steps.

In an earlier single round, the question left out most of those rules. It found 6 of 8 good ideas, while Scout found all 8.

The test is probably too easy. I invented both the markets and the right answers, and each market has 12 candidates at most. The next test needs a much larger market with less obvious answers. Until then, what Scout's extra steps clearly add is a record: checked quotes, a reason for every rejection and a brief to approve.

These live results are from before I added learning. The learning demo uses prepared AI replies.

Full results are in [evals/RESULTS.md](evals/RESULTS.md). To repeat the test, run `python -m evals.run --live --yes`. Its limit is $8.10 in estimated costs, and the last run used about $1.41. Without `--live`, it's a free check that the parts work together.

## Known limits

- Recent reviews stand in for sales, which marketplaces rarely publish.
- The starting points and pass mark are guesses. Real sales would be messier than the invented ones, and a handful of results can mislead.
- Scout reads a data file. It doesn't collect market data itself.

Run the tests with `python -m unittest`. Sample markets come from `python -m tools.make_sample`.

Built with [Claude Code](https://claude.com/claude-code).

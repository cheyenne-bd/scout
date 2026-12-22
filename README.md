# Scout

**The agent that decides what to make next, in a business designed to be run by AI.**

![The planned AI team: Scout finds, Creator makes, then publishing, a Marketer and an Analyst. Results go back to Scout, and the owner gets a morning update.](docs/hero.png)

## The bigger idea

What if a small business could run itself?

I'm building AI Ventures, a team of AI agents that finds an opportunity, makes the product, puts it on sale, promotes it, studies the results and uses them to choose the next one.

My job should take a few minutes each morning: see what sold and what it cost to run, then approve the next products. In time, even that approval could go to the AI, once its track record shows it makes the better call.

AI has made digital products cheap to make. The hard part now is knowing **what's worth making**, so that's where I started. Scout is that agent, and the part I've made public.

## Where it is today

| Step | Today | Where it's going |
|---|---|---|
| **Find** | Scout picks and predicts, shown here with sample data | Scout searches every day using live market data |
| **Approve** | I approve each product | The AI takes over as it earns trust |
| **Make** | Creator made our first puzzle book | Creator learns new kinds of products |
| **Publish** | I do it by hand | Automated |
| **Promote** | Not started | A Marketer agent brings in buyers |
| **Analyze** | Scout learns from simulated sales here | An Analyst agent studies real sales and costs, and tells Scout what it learned |
| **Report** | I check everything myself | A short update every morning: sales, costs and new products to approve |

**The first product is already on its way.** An earlier version of Scout found the idea, Creator made the book, and I reviewed it and submitted it to Amazon, where it's in review. Next come the first real sales to learn from.

More agents can join as the business needs them.

## What Scout looks for

A crowded bestseller list tells you what already worked for someone else. Scout looks for an **opening**: people are buying, interest is lasting, a newcomer can still get in, and buyers keep complaining about something you could fix.

![Scout recommending a garden birds puzzle book, using invented sample data](docs/demo.png)

In this sample market, it recommends a word search book about **garden birds**. Interest is growing, and buyers say the print is too small and the words repeat. That's a product with a reason to exist.

Knowing what to turn down matters just as much:

- **A hit film** has the best score of all, but someone else owns the characters.
- **Christmas** is a yearly peak, not growth.
- **A viral dance** is only two weeks old and may not last.
- **A theme that already failed** doesn't get a second try.

It also knows what Creator can make today, and when a new skill would open up a whole line of products instead of just one.

## How it learns

Before each product, Scout writes down how many it expects to sell. When the sales arrive, it corrects itself.

In the demo, it first guesses that fixing buyers' complaints can add up to 8 sales. After six products, it thinks the number is closer to **16**. By round five it has **changed its mind** about what to make next.

[See all six rounds](docs/loop.png)

## Decisions behind it

- **AI judges, code decides.** AI reads reviews and spots risks. Fixed rules make the final call, so every choice can be explained.
- **It has to show its evidence.** Code checks that each complaint is really in the review it came from.
- **It argues against itself.** Every pick has to face the strongest reason it could fail.
- **Learning has limits.** Good sales can change what Scout prefers, but never its safety rules.
- **It earns its independence.** Scout writes down a prediction before every product, so there's a track record to check before it gets more freedom. For now, I approve everything.

## Try it

You need Python 3.13. The demos are free, work offline and don't need an AI key.

```sh
git clone https://github.com/cheyenne-bd/scout.git
cd scout
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m scout products --demo   # What should we make?
python -m scout themes --demo     # Which version comes next?
python -m scout loop --demo       # Watch it learn
```

To use real AI on the sample markets, copy `.env.example` to `.env`, add an OpenAI API key and leave out `--demo` for `products` or `themes`. Each run has a limit of $1.50 in estimated costs.

## What's real and what isn't

The code and rules are real. **The markets, reviews and sales in this repo are invented**, and the demos use AI replies prepared in advance. The private project is planned to use licensed market data, which couldn't be shared here. The Amazon book is real, but it has no sales to report yet. So this shows how Scout works, not proof that its picks will sell.

I also tested it with real AI, including against simpler approaches. [Here's what I found and what I'd test next](evals/README.md).

Built with [Claude Code](https://claude.com/claude-code).

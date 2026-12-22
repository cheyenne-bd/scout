# Scout

**An AI agent that looks for business opportunities, then learns from what sells.**

![The full loop: find, approve, make, sell and learn. Scout handles the first and last steps.](docs/hero.png)

## The bigger idea

AI has made digital products cheap to make. The hard part now is knowing **what's worth making**.

I'm building AI Ventures, a small team of AI agents that takes a product from a signal in the market to something on sale, then uses the result to choose better next time. The aim is a business that runs with little daily work, while a person still makes the decisions that matter.

**The first product has already been through it.** An earlier version of Scout found the idea, Creator made the book, and I reviewed it and submitted it to Amazon. Next come the first real sales to learn from.

Scout is where that loop starts and ends. It's the part I've made public.

| Step | Who does it | Today |
|---|---|---|
| **Find** an opportunity | Scout | Working, shown here with sample data |
| **Approve** the brief | A person | Always a person |
| **Make** the product | Creator | First version working: it made our first puzzle book |
| **Sell** it | A person | First book submitted to Amazon, in review |
| **Learn** from sales | Scout | Working, shown here with simulated sales |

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
- **People keep the important decisions.** Nothing gets made without approval.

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

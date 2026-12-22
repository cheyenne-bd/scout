# How I tested Scout

## Choosing

I ran Scout with real AI on three invented markets, three times each. One of the markets isn't in the demo.

| Who chose | Good ideas found | Traps picked |
|---|---|---|
| Scout | 24 of 24 | 0 of 39 |
| The same AI, asked one question | 24 of 24 | 0 of 39 |
| Pick the bestsellers | 3 of 24 | 21 of 39 |

**What I learned:** on a short list, one well-written question chooses as well as Scout. That question included Scout's trend calculations and main rules. In an earlier single round without most of those rules, it found 6 of 8 good ideas, while Scout found all 8.

So the rules matter more than the number of AI steps. What a single question doesn't do is keep a record, make a prediction and learn from the result. That's why I built the learning loop next.

The test is probably too easy. I invented both the markets and the right answers, and each market has 12 candidates at most. The next test needs a much larger market with less obvious answers. These results are from before I added learning.

[Full results](RESULTS.md). To repeat the test, run `python -m evals.run --live --yes`. Its limit is $8.10 in estimated costs, and the last run used about $1.41. Without `--live`, it's a free check that the parts work together.

## Learning

In 300 invented markets with random buyer tastes, learning made predictions about 25% closer and raised sales by about 2%. Scout sold more in 86 markets, less in 18 and the same in 196. The market in the demo was chosen because the change of mind is easy to see.

To repeat this for free, run `python -m evals.loop`.

## Known limits

- Recent reviews stand in for sales, which marketplaces rarely publish.
- The starting points and pass mark are guesses. Real sales would be messier, and a handful of results can mislead.
- Scout reads a data file. It doesn't collect market data itself.

To teach Scout from real sales, add each prediction's `points` and the units sold to the history in a file like [creator.json](../data/creator.json).

Run the tests with `python -m unittest`. Sample markets come from `python -m tools.make_sample`.

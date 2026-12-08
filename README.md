# 0/1 Knapsack Blitz — exact fastest solver

Entry for the make.fun bounty
[u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313).

`main.py` (Python 3.13, standard library only) reads the batch of 0/1
knapsack cases from `/input/<id>.in` — first line `T`, then per case
`N W` followed by `N` lines of `weight value` — and writes the exact
maximum total value per case, one per line, to `/output/<id>.out`.

## Method

Per case, unusable items (heavier than the capacity, or value 0) are
dropped first. Then the cheapest exact method for the case's shape runs:

- **Everything fits** — total usable weight ≤ capacity: answer is the
  total value.
- **DP over capacities** when `n × W` is small.
- **DP over values** (minimum weight per value) when `n × total value`
  is small.
- **Meet in the middle** when `n ≤ 30`: enumerate both halves, prune
  the right half to its Pareto frontier, and complete each left subset
  by binary search.

Identical items are binary-split into bundles before either DP, so
many-equal-item cases need only logarithmically many passes per group.
Costs are estimated per case and the minimum-cost applicable method is
chosen, matching the four bounds every graded case satisfies.

## License

MIT — see `LICENSE`.

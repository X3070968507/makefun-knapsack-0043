"""Exact 0/1 knapsack batch solver (make.fun program/v1).

Reads the single batch file in /input/<id>.in and writes one answer per
case to /output/<id>.out.  Each case is solved by whichever exact method
is cheapest for its shape:

* all usable items fit            -> sum of values
* small capacity                  -> DP over capacities
* small total value               -> DP over values (min weight)
* few usable items                -> meet in the middle with a
                                     Pareto-pruned second half

The bounty guarantees every case meets at least one of those bounds, so
picking the cheapest applicable method keeps every case fast.
"""

import os
from bisect import bisect_right


def _bundle(items):
    """Binary-split groups of identical items into O(log count) bundles.

    Each bundle is itself a 0/1 item, so exactness is preserved while
    cases with many equal items need far fewer DP passes.
    """
    if len(items) < 40:
        return items
    counts = {}
    for item in items:
        counts[item] = counts.get(item, 0) + 1
    if len(counts) == len(items):
        return items
    bundled = []
    for (w, v), count in counts.items():
        take = 1
        while count:
            k = take if take < count else count
            bundled.append((w * k, v * k))
            count -= k
            take <<= 1
    return bundled


def _dp_capacity(items, cap):
    dp = [0] * (cap + 1)
    for w, v in _bundle(items):
        if w <= cap:
            # Slice form of the descending scan; zip pairs dp[c] with
            # the pre-item dp[c - w] because the right side is built
            # fully before assignment.
            dp[w:] = [a if a >= b + v else b + v
                      for a, b in zip(dp[w:], dp)]
    return dp[cap]


def _dp_value(items, cap, total_value):
    inf = cap + 1  # any weight above cap is equally useless
    dp = [inf] * (total_value + 1)
    dp[0] = 0
    for w, v in _bundle(items):
        dp[v:] = [a if a <= b + w else b + w
                  for a, b in zip(dp[v:], dp)]
    for x in range(total_value, -1, -1):
        if dp[x] <= cap:
            return x
    return 0


def _meet_in_middle(items, cap):
    mid = len(items) // 2
    left, right = items[:mid], items[mid:]

    # Enumerate the right half, then keep only Pareto-optimal pairs:
    # sorted by weight ascending, values strictly increasing.
    pairs = [(0, 0)]
    for w, v in right:
        pairs += [(pw + w, pv + v) for pw, pv in pairs if pw + w <= cap]
    pairs.sort()
    weights = []
    values = []
    best = -1
    for w, v in pairs:
        if v > best:
            weights.append(w)
            values.append(v)
            best = v

    # Enumerate the left half and complete each subset optimally.
    subsets = [(0, 0)]
    for w, v in left:
        subsets += [(pw + w, pv + v) for pw, pv in subsets if pw + w <= cap]
    answer = 0
    for w, v in subsets:
        i = bisect_right(weights, cap - w) - 1
        total = v + values[i]
        if total > answer:
            answer = total
    return answer


def solve_case(items, cap):
    usable = [(w, v) for w, v in items if w <= cap and v > 0]
    if not usable or cap == 0:
        return 0
    total_weight = 0
    total_value = 0
    for w, v in usable:
        total_weight += w
        total_value += v
    if total_weight <= cap:
        return total_value

    n = len(usable)
    eff_cap = cap if cap < total_weight else total_weight
    cap_cost = n * (eff_cap + 1)
    val_cost = n * (total_value + 1)

    if n <= 30:
        mitm_cost = 1 << ((n + 1) // 2)
        if mitm_cost * 4 <= cap_cost and mitm_cost * 4 <= val_cost:
            return _meet_in_middle(usable, cap)
    if cap_cost <= val_cost:
        return _dp_capacity(usable, eff_cap)
    return _dp_value(usable, cap, total_value)


def solve_bytes(data):
    nums = list(map(int, data.split()))
    if not nums:
        return b""
    t = nums[0]
    pos = 1
    out = []
    for _ in range(t):
        n, cap = nums[pos], nums[pos + 1]
        pos += 2
        items = list(zip(nums[pos:pos + 2 * n:2], nums[pos + 1:pos + 2 * n:2]))
        pos += 2 * n
        out.append(str(solve_case(items, cap)))
    return ("\n".join(out) + "\n").encode()


def main():
    names = []
    if os.path.isdir("/input"):
        names = [n for n in os.listdir("/input") if n.endswith(".in")]
    if names:
        name = sorted(names)[0]
        with open(os.path.join("/input", name), "rb") as fh:
            data = fh.read()
        os.makedirs("/output", exist_ok=True)
        out_name = name[:-3] + ".out"
        with open(os.path.join("/output", out_name), "wb") as fh:
            fh.write(solve_bytes(data))
    else:  # local/manual fallback only; the grader uses /input + /output
        import sys
        sys.stdout.buffer.write(solve_bytes(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()

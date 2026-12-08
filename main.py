import os
from bisect import bisect_right

INF = 1 << 62


def solve_cap(items, W):
    # dp[c] = max value with weight exactly <= c (kept as best for capacity c).
    W1 = W + 1
    dp = [0] * W1
    for w, v in items:
        # map stops at the shortest input, so dp[w:] pairs with dp[:W+1-w]+v.
        dp[w:] = list(map(max, dp[w:], map(v.__add__, dp)))
    return dp[W]


def solve_val(items, W, V):
    # dp[x] = min weight achieving value exactly x.
    V1 = V + 1
    dp = [INF] * V1
    dp[0] = 0
    for w, v in items:
        dp[v:] = list(map(min, dp[v:], map(w.__add__, dp)))
    for x in range(V, -1, -1):
        if dp[x] <= W:
            return x
    return 0


def _subsets(items, W):
    subs = [(0, 0)]
    for w, v in items:
        add = [(a + w, b + v) for a, b in subs if a + w <= W]
        subs += add
    subs.sort(key=lambda p: (p[0], -p[1]))
    pruned_w = []
    pruned_v = []
    best = -1
    for a, b in subs:
        if b > best:
            best = b
            pruned_w.append(a)
            pruned_v.append(b)
    return pruned_w, pruned_v


def solve_mitm(items, W):
    n = len(items)
    half = n // 2
    aw, av = _subsets(items[:half], W)
    bw, bv = _subsets(items[half:], W)
    best = 0
    for a, va in zip(aw, av):
        i = bisect_right(bw, W - a) - 1
        if i >= 0:
            s = va + bv[i]
            if s > best:
                best = s
    return best


def solve_case(items, W):
    # items: usable (weight <= W), value > 0 only.
    n = len(items)
    if n == 0 or W == 0:
        return 0
    total_w = 0
    total_v = 0
    for w, v in items:
        total_w += w
        total_v += v
    if total_w <= W:
        return total_v
    cap_cost = n * (W + 1) if W <= 2000000 else None
    val_cost = n * (total_v + 1) if total_v <= 2000000 else None
    mitm_cost = (1 << (n // 2 + 1)) * 16 if n <= 30 else None
    # Pick the cheapest estimated method.
    best_cost = None
    best_m = -1
    if cap_cost is not None and (best_cost is None or cap_cost < best_cost):
        best_cost = cap_cost
        best_m = 0
    if val_cost is not None and (best_cost is None or val_cost < best_cost):
        best_cost = val_cost
        best_m = 1
    if mitm_cost is not None and (best_cost is None or mitm_cost < best_cost):
        best_cost = mitm_cost
        best_m = 2
    if best_m == 0:
        return solve_cap(items, W)
    if best_m == 1:
        return solve_val(items, W, total_v)
    if best_m == 2:
        return solve_mitm(items, W)
    # No bound's DP applies and n > 30: exact Pareto-frontier fallback.
    front = [(0, 0)]
    for w, v in items:
        cand = [(a + w, b + v) for a, b in front if a + w <= W]
        merged = sorted(front + cand, key=lambda p: (p[0], -p[1]))
        new = []
        best = -1
        for a, b in merged:
            if b > best:
                best = b
                new.append((a, b))
        front = new
    return front[-1][1]


def main():
    # The harness mounts the case at /input and /output; its process driver
    # instead hands the same directories through these variables (as the
    # house null entry does), so honour them with /input and /output as
    # defaults. Answer every .in file present, one .out each.
    in_dir = os.environ.get('MAKEFUN_INPUT_DIR', '/input')
    out_dir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    os.makedirs(out_dir, exist_ok=True)
    for name in sorted(os.listdir(in_dir)):
        if not name.endswith('.in'):
            continue
        stem = name[:-3]
        with open(os.path.join(in_dir, name), 'rb') as f:
            data = f.read()
        nums = list(map(int, data.split()))
        p = 0
        T = nums[0]
        p = 1
        out = []
        for _ in range(T):
            N = nums[p]
            W = nums[p + 1]
            p += 2
            if N == 0 or W == 0:
                p += 2 * N
                out.append('0')
                continue
            items = []
            for _ in range(N):
                w = nums[p]
                v = nums[p + 1]
                p += 2
                if w <= W and v > 0:
                    items.append((w, v))
            out.append(str(solve_case(items, W)))
        with open(os.path.join(out_dir, stem + '.out'), 'wb') as f:
            f.write(('\n'.join(out) + '\n').encode())


main()

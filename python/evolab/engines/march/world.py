"""The March mutual-learning model: state and one period. Integers only. Declared choices: see `__init__.py` and docs/engines/march.md."""
from .. import philox

S_SETUP, S_SOCIALIZE, S_CODE, S_ZERO_VOTE, S_LEAVE, S_REPLACE, S_TURBULENCE = range(7)
PPM = 1_000_000


def word(seed, stream, tick, subject, j):
    """32-bit word for dimension j: word (j & 3) of the draw with index j >> 2."""
    return philox.draw(seed, stream, tick, subject, j >> 2)[j & 3]


def words(seed, stream, tick, subject, m):
    """`word(..., j)` for j = 0 .. m-1, computing each draw once (same values, a quarter of the Philox calls)."""
    out = []
    for q in range((m + 3) // 4):
        out.extend(philox.draw(seed, stream, tick, subject, q))
    return out[:m]


def bernoulli(x, ppm):
    """True with probability ppm / 10^6 for x uniform on 0 .. 2^32-1 (exact: x / 2^32 < ppm / 10^6)."""
    return x * PPM < (ppm << 32)


class Model:
    def __init__(self, cfg):
        w, v = cfg["world"], cfg["variant"]
        self.seed, self.m, self.n = cfg["seed"], w["m"], w["n"]
        self.p2, self.p3, self.p4 = w["p2_ppm"], w["p3_ppm"], w["p4_ppm"]
        self.p1 = [w["p1_fast_ppm"] if i < w["fast_count"] else w["p1_slow_ppm"] for i in range(self.n)]
        self.fast = [i < w["fast_count"] for i in range(self.n)]
        self.measure, self.zero_votes, self.member_update = v["knowledge_measure"], v["zero_votes"], v["member_update"]
        self.k_zero, self.env_timing, self.zero_score = v["k_when_code_zero"], v["env_timing"], v["zero_score"]
        self.tick = 0
        s = self.seed
        self.reality = [1 if word(s, S_SETUP, 0, 0, j) >> 31 else -1 for j in range(self.m)]
        self.beliefs = [[(word(s, S_SETUP, 0, 1 + i, j) * 3 >> 32) - 1 for j in range(self.m)] for i in range(self.n)]
        self.code = [0] * self.m
        self.counts = {"code_changes": 0, "member_changes": 0, "turnovers": 0, "flips": 0}
        self.superior = 0
        self._thresholds = {}

    # --- scores -----------------------------------------------------------------------------------------------------------------------
    def correct(self, b):
        return sum(1 for x, r in zip(b, self.reality) if x == r)

    def net(self, b):
        return sum(x * r for x, r in zip(b, self.reality))

    def score(self, b):
        return self.net(b) if self.measure == "net" else self.correct(b)

    # --- code learning ----------------------------------------------------------------------------------------------------------------
    def update_code_at(self, x, k):
        """True with probability 1 - (1 - p2)^k, exactly: x / 2^32 < 1 - ((10^6 - p2) / 10^6)^k  <=>  x * 10^(6k) < (10^(6k) - (10^6 - p2)^k) << 32."""
        t = self._thresholds.get(k)
        if t is None:
            scale = PPM ** k
            t = self._thresholds[k] = (scale, (scale - (PPM - self.p2) ** k) << 32)
        return x * t[0] < t[1]

    def effective(self, t, b, i):
        """What member i puts forward this period: its beliefs with every zero replaced by a fair random +-1 (`zero_votes = "random"`),
        else the stored beliefs. Temporary: the stored beliefs are untouched."""
        if self.zero_votes == "abstain":
            return b
        w = words(self.seed, S_ZERO_VOTE, t, i, self.m)
        return [x if x else (1 if w[j] >> 31 else -1) for j, x in enumerate(b)]

    def learn_code(self, t, beliefs, code):
        """Returns the code after learning from the given (start-of-period) beliefs."""
        put = [self.effective(t, b, i) for i, b in enumerate(beliefs)]
        scored = put if self.zero_score == "randomized" else beliefs
        code_score = self.score(code)
        group = [i for i in range(self.n) if self.score(scored[i]) > code_score]
        self.superior = len(group)
        new = list(code)
        code_words = words(self.seed, S_CODE, t, 0, self.m)
        for j in range(self.m):
            plus = sum(1 for i in group if put[i][j] == 1)
            minus = sum(1 for i in group if put[i][j] == -1)
            total = plus - minus
            if total == 0:
                continue
            majority = 1 if total > 0 else -1
            if code[j] == majority:
                continue
            k = plus + minus if (code[j] == 0 and self.k_zero == "voters") else abs(total)
            if self.update_code_at(code_words[j], k):
                new[j] = majority
                self.counts["code_changes"] += 1
        return new

    # --- members ----------------------------------------------------------------------------------------------------------------------
    def learn_member(self, t, i, b, code):
        new = list(b)
        w = words(self.seed, S_SOCIALIZE, t, i, self.m)
        for j in range(self.m):
            c = code[j]
            if c == 0 or not bernoulli(w[j], self.p1[i]):
                continue
            if self.member_update == "one_step":
                if b[j] != c:
                    new[j] = c
            elif b[j] == 0:
                new[j] = c
            elif b[j] == -c:
                new[j] = 0
            self.counts["member_changes"] += new[j] != b[j]
        return new

    # --- environment ------------------------------------------------------------------------------------------------------------------
    def turnover(self, t):
        for i in range(self.n):
            if bernoulli(word(self.seed, S_LEAVE, t, i, 0), self.p3):
                self.beliefs[i] = [(x * 3 >> 32) - 1 for x in words(self.seed, S_REPLACE, t, i, self.m)]
                self.counts["turnovers"] += 1

    def turbulence(self, t):
        w = words(self.seed, S_TURBULENCE, t, 0, self.m)
        for j in range(self.m):
            if bernoulli(w[j], self.p4):
                self.reality[j] = -self.reality[j]
                self.counts["flips"] += 1

    def step(self):
        self.tick += 1
        t = self.tick
        if self.env_timing == "start":
            self.turnover(t)
            self.turbulence(t)
        old_code, old_beliefs = self.code, self.beliefs
        self.code = self.learn_code(t, old_beliefs, old_code)
        self.beliefs = [self.learn_member(t, i, old_beliefs[i], old_code) for i in range(self.n)]
        if self.env_timing == "end":
            self.turnover(t)
            self.turbulence(t)

    # --- observation ------------------------------------------------------------------------------------------------------------------
    def row(self):
        slow = [b for b, f in zip(self.beliefs, self.fast) if not f]
        fast = [b for b, f in zip(self.beliefs, self.fast) if f]
        return {"tick": self.tick, "n": self.n, "m": self.m,
                "code_correct": self.correct(self.code), "code_net": self.net(self.code), "code_nonzero": sum(1 for c in self.code if c),
                "members_correct": sum(self.correct(b) for b in self.beliefs), "members_net": sum(self.net(b) for b in self.beliefs),
                "slow_count": len(slow), "slow_correct": sum(self.correct(b) for b in slow), "slow_net": sum(self.net(b) for b in slow),
                "fast_count": len(fast), "fast_correct": sum(self.correct(b) for b in fast), "fast_net": sum(self.net(b) for b in fast),
                "superior": self.superior, **self.counts}

    def state_bytes(self):
        out = self.tick.to_bytes(8, "little") + bytes(1 if r == 1 else 0 for r in self.reality) + bytes(c + 1 for c in self.code)
        for b in self.beliefs:
            out += bytes(x + 1 for x in b)
        return out + b"".join(self.counts[k].to_bytes(8, "little") for k in sorted(self.counts))

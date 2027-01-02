"""The NK landscape (Kauffman; Levinthal 1997, section 2) and initial firms, with integer contributions and keyed randomness.

Choices the sources do not fix, declared here (docs/engines/firm.md):
- A contribution is an integer drawn uniformly from 0 .. 2^16-1 (Levinthal: a real in [0, 1]); fitness is the SUM of the N
  contributions, so fitness comparisons are exact and ties are real ties, which the continuous model never has.
- Interaction structure: `successive` (Levinthal's main case: the K elements after locus i, circular) or `random` (K other loci
  drawn without replacement per locus; Levinthal footnote 4 says similar behaviour, Kauffman 1989).
- Random draws: the counter-based keyed scheme of DR-003, stream 0 (reserved for world set-up, as in the cell kernel):
  tick 0 = initial forms, tick 1 = contribution tables, tick 2 = interaction sets.
- A timed landscape change (world.landscape_change) redraws the contribution table of chosen decisions with NEW keys (tick tag
  1000 + 2c for a common function, 1001 + 2c for a firm's private one, c the number of the change), so the earlier tables, which are
  never redrawn for other decisions, are untouched. The interaction sets (partners) never change.
"""
from ..philox import below, draw

WORLD_STREAM = 0
TICK_INIT, TICK_TABLE, TICK_NEIGHBOURS = 0, 1, 2
TICK_SHARED_SET, TICK_FIRM_TABLE, TICK_FIRM_NEIGHBOURS = 3, 5, 6
TICK_CHANGE = 1000   # landscape change number c (0, 1, ...) draws its new tables at tick tag 1000 + 2c (common) and 1001 + 2c (private); set-up tags are 0..6
CONTRIBUTION_BITS = 16
MAX_N = 32          # a firm is one 32-bit word of decisions
MAX_K = 15          # the table index has K+1 bits and must fit the 16-bit draw index


class Landscape:
    def __init__(self, n, k, neighbours, seed, firm=None, shared=None):
        """`shared` is the set of decisions whose contribution function (partners and table) is common to all firms;
        the others are private to `firm` (Csaszar & Siggelkow 2010, section 3.2). With shared=None every function is common."""
        if not (isinstance(n, int) and 1 <= n <= MAX_N):
            raise ValueError(f"n must be an integer in 1..{MAX_N}")
        if not (isinstance(k, int) and 0 <= k <= min(n - 1, MAX_K)):
            raise ValueError(f"k must be an integer in 0..{min(n - 1, MAX_K)}")
        if neighbours not in ("successive", "random"):
            raise ValueError("neighbours must be 'successive' or 'random'")
        self.n, self.k, self.mode, self.seed = n, k, neighbours, seed
        if shared is not None and (firm is None or not set(shared) <= set(range(n))):
            raise ValueError("a private landscape needs a firm and a shared set inside 0..n-1")
        self.firm, self.shared = firm, None if shared is None else frozenset(shared)
        self.partners = [self._partners(i) for i in range(n)]
        self.table = []
        for i in range(n):
            tick, subject = self._key(i, TICK_TABLE, TICK_FIRM_TABLE)
            self.table.append([draw(seed, WORLD_STREAM, tick, subject, s)[0] >> (32 - CONTRIBUTION_BITS) for s in range(1 << (k + 1))])
        self._bounds = None

    def redraw(self, decision, change):
        """Replace the contribution table of `decision` by a new draw: change number `change` (0, 1, ...). A decision whose function is
        common to all firms gets the same new table in every landscape object; a private one gets the firm's own new table.
        Invalidates the cached bounds. The partners of the decision are not redrawn."""
        if not 0 <= decision < self.n:
            raise ValueError("decision out of range")
        tick, subject = self._key(decision, TICK_CHANGE + 2 * change, TICK_CHANGE + 2 * change + 1)
        self.table[decision] = [draw(self.seed, WORLD_STREAM, tick, subject, s)[0] >> (32 - CONTRIBUTION_BITS) for s in range(1 << (self.k + 1))]
        self._bounds = None

    def _key(self, i, common_tick, private_tick):
        if self.shared is None or i in self.shared:
            return common_tick, i
        return private_tick, self.firm * MAX_N + i

    def _partners(self, i):
        if self.mode == "successive":
            return [(i + 1 + j) % self.n for j in range(self.k)]
        pool = [x for x in range(self.n) if x != i]
        chosen = []
        tick, subject = self._key(i, TICK_NEIGHBOURS, TICK_FIRM_NEIGHBOURS)
        for j in range(self.k):                        # partial Fisher-Yates, one keyed draw per pick
            pick = j + below(draw(self.seed, WORLD_STREAM, tick, subject, j)[0], len(pool) - j)
            pool[j], pool[pick] = pool[pick], pool[j]
            chosen.append(pool[j])
        return chosen

    def contribution_index(self, i, bits):
        index = (bits >> i) & 1
        for j, p in enumerate(self.partners[i]):
            index |= ((bits >> p) & 1) << (j + 1)
        return index

    def fitness(self, bits):
        return sum(self.table[i][self.contribution_index(i, bits)] for i in range(self.n))

    def bounds(self):
        """(minimum, maximum) fitness over all forms. Exhaustive, so only for n <= 20 (tests, scaled performance)."""
        if self.n > 20:
            raise ValueError("exhaustive search is limited to n <= 20")
        if self._bounds is None:
            values = [self.fitness(b) for b in range(1 << self.n)]
            self._bounds = (min(values), max(values))
        return self._bounds

    def max_fitness(self):
        return self.bounds()[1]


def shared_set(seed, n, count):
    """Which `count` of the n decisions have a contribution function common to all firms: a keyed partial Fisher-Yates."""
    if not 0 <= count <= n:
        raise ValueError("shared must be in 0..n")
    pool = list(range(n))
    for j in range(count):
        pick = j + below(draw(seed, WORLD_STREAM, TICK_SHARED_SET, 0, j)[0], n - j)
        pool[j], pool[pick] = pool[pick], pool[j]
    return sorted(pool[:count])


def initial_form(seed, firm, n):
    """A uniformly random form: the low n bits of one keyed 32-bit word."""
    return draw(seed, WORLD_STREAM, TICK_INIT, firm, 0)[0] & ((1 << n) - 1)

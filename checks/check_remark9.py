"""Remark 9: Definition 11 and the fresh instance.

Remark 9 of the paper says that Definition 11 (the content of a blank-node
graph, through ALL its ground instances over N) is correct for the bases of
the paper because they are monotone and uniform: for a regime the single fresh instance
ν_sk already decides what a blank-node graph implies, and the remaining pairs
— those built from several instances at once, or from instances that identify
two blank nodes — agree with it; for a base that is not monotone they need
not, and Definition 11 can then deny an implication that the fresh instance,
and Skolemization of the antecedent, would grant. ("And uniform" entered the
remark after this check: the third base below is monotone and still disagrees.)

What is computed, from the definitions only (no lemma, no pruning):
  Def 11 verdict   every generating pair of [[G]]+ ⊔ [[H]]- lies in I_B
                   (issrdf.frame.iss_entails with the base's frame);
  fresh verdict    the same test for the GROUND graph ν_sk(G), ν_sk an
                   injection of bnodes(G) into names of N occurring in neither
                   G, H nor V (Definition 12 supplies it).
Every generating pair of the fresh test is one of Definition 11's, so the
fresh verdict can only be the more generous one; that is asserted. When the
fresh instance grants and Definition 11 denies, the denying pairs are sorted
by the set x of instance mappings whose instances they union (∇ is the
symjunction of the adjunctions ⊔x, Definition 6):
  several instances at once      |x| > 1
  identifies two blank nodes     x = {ν}, ν not injective
  blank node to a name in use    x = {ν}, ν injective, some value in G, H or V
  another fresh instance         x = {ν}, ν injective into unused names

Three kinds of base over N (Definition 13 requires only Containment):
  closure     B_R of Definition 13, cl_R of Definition 4: monotone, uniform.
              The paper's bases. Expected: no disagreement.
  unclosed    the rule instances of R taken as pairs <A, {c}> (<A, ∅> for ⊥)
              without closing, plus Containment: Remark 10's base. Uniform,
              not monotone ("by omission"). Expected: disagreement.
  injective   cl_R with instances fired only at injective bindings of the
              metavariables: monotone, closed under injective renamings, but
              not under maps that identify two terms, so not uniform
              (Definition 4(2)). Shows which hypothesis each kind of pair
              leans on.

Exhaustive over two universes:
  one blank node   V = {p, q}, individual a, spare s; G: all graphs of ≤ 2
                   triples over {a, _x} × {p, q} × {a, _x} (37); H likewise
                   with _y (37); the 70 regimes of check_exhaustive.py.
  two blank nodes  V = {p}, spares s1, s2; G: all graphs of ≤ 2 triples
                   (s, p, o) with s, o ∈ {_x, _y, p} (46); H: ≤ 1 such triple
                   over {_z, _w, p} (10); the 28 single-rule regimes with
                   premise (X, p, Y) and conclusion over {X, Y, p} or ⊥.

Usage: python3 check_remark9.py [closure|unclosed|injective|all] [quick]
       ("quick": the 5 multi-rule regimes / the first 6 single-rule ones)"""
import os, sys
_HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(_HERE), _HERE]
import itertools, time
from functools import lru_cache
from issrdf import (Universe, BOT, VARS, is_var, inst, terms, names, bnodes, make_closure, make_good,
                    mappings, instances, content_pos, content_neg, adj_many, adj_iter, pos_role)
import check_exhaustive as E

U1 = Universe(V=('p', 'q'), INDIV=('a',), SPARE=('s',), BN_G=('_x',), BN_H=('_y',))
U2 = Universe(V=('p',), INDIV=(), SPARE=('s1', 's2'), BN_G=('_x', '_y'), BN_H=('_z', '_w'))

KINDS = ('several instances at once', 'identifies two blank nodes',
         'blank node to a name in use', 'another fresh instance')

# ---------------------------------------------------------------- the three bases

def good_closure(R, U):
    return make_good(make_closure(R, U.V))

def good_injective(R, U):
    return make_good(make_closure(R, U.V, injective_only=True))

def good_unclosed(R, U):
    """Remark 10's base: Containment, plus the rule instances as pairs, not closed.
    <Γ, Δ> is a pair iff Γ ∩ Δ ≠ ∅, or some instance <A, c> of R has A = Γ and
    Δ = {c} (Δ = ∅ when c = ⊥). Instances over terms(Γ) ∪ V, as in make_closure."""
    @lru_cache(maxsize=None)
    def good(pair):
        Gam, Del = pair
        if Gam & Del:
            return True
        T = sorted(terms(Gam) | set(U.V))
        for prem, conc in R:
            pv = sorted({u for t in prem for u in t if is_var(u)})
            for img in itertools.product(T, repeat=len(pv)):
                sub = dict(zip(pv, img))
                if frozenset(inst(t, sub) for t in prem) != Gam:
                    continue
                if (conc == BOT and not Del) or (conc != BOT and Del == frozenset({inst(conc, sub)})):
                    return True
        return False
    return good

BASES = {'closure': good_closure, 'unclosed': good_unclosed, 'injective': good_injective}

# ---------------------------------------------------------------- graphs and regimes

def graphs(triples, maxsize):
    gs = [frozenset()]
    for k in range(1, maxsize + 1):
        gs += [frozenset(c) for c in itertools.combinations(triples, k)]
    return gs

def universe1(quick):
    tr = lambda bn: [(s, p, o) for s in ('a', bn) for p in U1.V for o in ('a', bn)]
    regs = [(f"single[{i}]", R) for i, R in enumerate(E.single_rule_regimes())] + list(E.MULTI.items())
    if quick:
        regs = list(E.MULTI.items())
    return U1, graphs(tr('_x'), 2), graphs(tr('_y'), 2), regs

def universe2(quick):
    tr = lambda b1, b2: [(s, 'p', o) for s in (b1, b2, 'p') for o in (b1, b2, 'p')]
    concs = [BOT] + list(itertools.product(('X', 'Y', 'p'), repeat=3))
    regs = [(f"single[{i}]", (((('X', 'p', 'Y'),), c),)) for i, c in enumerate(concs)]
    if quick:
        regs = regs[:6]
    return U2, graphs(tr('_x', '_y'), 2), graphs(tr('_z', '_w'), 1), regs

# ---------------------------------------------------------------- the two verdicts

def skolem(G, H, U):
    """ν_sk: an injection of bnodes(G) into names of N occurring in neither G, H nor V
    (Definition 12), spare IRIs first."""
    free = set(U.N) - names(G) - names(H) - set(U.V)
    pool = [n for n in U.SPARE if n in free] + [n for n in U.N if n in free and n not in U.SPARE]
    bn = sorted(bnodes(G))
    assert len(pool) >= len(bn), "N not admissible (Definition 12)"
    return dict(zip(bn, pool))

def kind_of(x, G, H, U):
    if len(x) > 1:
        return KINDS[0]
    nu = x[0]; vals = [nu[b] for b in sorted(nu)]
    if len(set(vals)) < len(vals):
        return KINDS[1]
    free = set(U.N) - names(G) - names(H) - set(U.V)
    return KINDS[3] if all(v in free for v in vals) else KINDS[2]

def denying_kinds(good, G, H, negH, U, nu_sk):
    """Kinds of the pairs of [[G]]+ ⊔ [[H]]- not in the frame, by the set x they come from.
    The pair of ⊔x is the adjunction of the instances' positive roles (Definition 6)."""
    maps = mappings(G, U); kinds = set()
    for r in range(1, len(maps) + 1):
        for x in itertools.combinations(maps, r):
            if x == (nu_sk,):
                continue
            P = adj_many(adj_many(pos_role(t) for t in sorted(inst(t, nu) for t in G)) for nu in x)
            if not all(good(pr) for pr in adj_iter(P, negH)):
                kinds.add(kind_of(x, G, H, U))
    return kinds

def run(which='all', quick=False):
    total_disagree = {}
    for uname, (U, GS, HS, regs) in (('one blank node', universe1(quick)), ('two blank nodes', universe2(quick))):
        POS = {G: content_pos(G, U) for G in GS}                 # Definition 11
        NEG = {H: content_neg(H, U) for H in HS}
        for bname, make in BASES.items():
            if which not in ('all', bname):
                continue
            t0 = time.time()
            n = fresh_yes = def11_yes = disagree = bn_cases = 0
            by_kind = {k: 0 for k in KINDS}; unions_only = 0; example = None
            for label, R in regs:
                good = make(R, U)
                for G in GS:
                    for H in HS:
                        assert U.admissible(G, H)
                        n += 1; bn_cases += bool(bnodes(G))
                        nu_sk = skolem(G, H, U)
                        Gsk = frozenset(inst(t, nu_sk) for t in G)
                        fresh = all(good(pr) for pr in adj_iter(content_pos(Gsk, U), NEG[H]))
                        def11 = all(good(pr) for pr in adj_iter(POS[G], NEG[H]))
                        assert fresh or not def11            # the fresh pairs are among Def 11's
                        fresh_yes += fresh; def11_yes += def11
                        if fresh and not def11:
                            disagree += 1
                            kinds = denying_kinds(good, G, H, NEG[H], U, nu_sk)
                            assert kinds
                            for k in kinds:
                                by_kind[k] += 1
                            unions_only += kinds == {KINDS[0]}
                            cand = (len(G) + len(H), label, sorted(G), sorted(H), sorted(kinds))
                            example = cand if example is None or cand[0] < example[0] else example
            total_disagree[(bname, uname)] = disagree
            print(f"{bname} base, {uname}: regimes {len(regs)}, cases {n} ({bn_cases} with blank nodes in G), "
                  f"fresh grants {fresh_yes}, Def 11 grants {def11_yes}, "
                  f"fresh grants / Def 11 denies {disagree}, {time.time()-t0:.0f}s", flush=True)
            if disagree:
                print("    denied by: " + "; ".join(f"{k} {v}" for k, v in by_kind.items())
                      + f"; several instances at once ONLY {unions_only}", flush=True)
                _, label, g, h, kinds = example
                print(f"    smallest example: regime {label}, G={g}, H={h}, denied by {kinds}", flush=True)
    print("TOTAL fresh grants / Def 11 denies: "
          + ", ".join(f"{b} {u} {v}" for (b, u), v in total_disagree.items()), flush=True)
    return total_disagree

if __name__ == '__main__':
    args = sys.argv[1:]
    run(next((a for a in args if a in BASES or a == 'all'), 'all'), 'quick' in args)

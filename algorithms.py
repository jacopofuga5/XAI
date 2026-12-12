"""
Deletion, grow, QuickXplain and FastDiag for the project "Explain my Planner".

    python3 algorithms.py        # Part A and Part B
    python3 algorithms.py A      # Part A only (instance 12)
    python3 algorithms.py B      # Part B only (AIDAMS timetable)

Requirements: Python 3 and MiniZinc (solver Gecode) available as the command `minizinc`.

--------------------------------------------------------------------------------------------
HOW PYTHON TALKS TO MINIZINC
--------------------------------------------------------------------------------------------
The algorithms never solve anything by themselves. Each time they need to know "does this set
of requests have a solution?" they call a function `consistent(S)`. That function:

  1. writes the data  KEPT={r1,r3,...};   (the requests that are switched on),
  2. runs the command  minizinc --solver gecode check.mzn -D "KEPT={...};"
     (check.mzn includes the model and switches on only the requests of KEPT),
  3. reads what MiniZinc prints: "=====UNSATISFIABLE=====" -> False (no solution),
     a line "----------" (the end of a printed solution)   -> True  (a solution exists).

So one check = one MiniZinc run. The cost of an algorithm is its number of checks.
In Part B the check also receives WHO and BANNED (a lecture and slots it may not use); this is
how "the decision is false" is asked for the explanations (AXp / CXp).

--------------------------------------------------------------------------------------------
THE FOUR ALGORITHMS (C: requests ranked from the most to the least important)
--------------------------------------------------------------------------------------------
* deletion(C)     one MUS (a conflict). Start from all of C and try to remove the requests one
                  by one, the least important first. If what is left still has no solution, the
                  request was not needed: drop it. Otherwise it is needed: keep it.
                  What remains is a MUS made of important requests. Cost: n checks.
* grow(C)         one MSS (a maximal consistent set), hence one MCS (a repair). Start from the
                  empty set and add the requests one by one, the most important first, keeping
                  each one only if the set still has a solution. The requests refused are an MCS
                  (the least important ones are the ones given up). Cost: n checks.
* quickxplain     the PREFERRED conflict, with few checks. QX(C, B): C are the candidates, B the
                  background (always kept). Rule 1: if B alone has no solution, no candidate is
                  needed. Rule 2: if one candidate is left, it is needed. Rule 3: cut C in two
                  halves C1 (more important) and C2; search C2 with C1 added to the background,
                  then search C1 with what was found in C2 added to the background.
                  A whole half is thrown away with one check.
* fastdiag        the PREFERRED repair, with few checks. FD(C, K): K are the requests still kept.
                  If K has a solution, nothing more must go. If one candidate is left, it must go.
                  Otherwise cut C in C1, C2: look for what to remove in C1 (keeping C2), then in
                  C2 (keeping what is left of K after D1). Same shape as QuickXplain, but the
                  halves are removed from K instead of being added to the background.

`changed` is False when the caller has already checked the set (the answer is known): the check
is then skipped and not counted.

HOW CHECKS ARE COUNTED (as in the lectures). QuickXplain and FastDiag begin with one check of the
whole set ("there is a conflict"): it is check number 1. Deletion and grow use n checks.

For AXp / CXp (Part B) the same two algorithms are used with another check: "the facts, the kept
wishes and 'the decision is false' have a solution?". It is monotone, so QuickXplain gives an
AXp (a minimal set of wishes that forces the decision) and FastDiag a CXp (a minimal set of
wishes to relax so that the decision can change).
"""
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


# ---------------------------------------------------------------------------------------------
# Talking to MiniZinc
# ---------------------------------------------------------------------------------------------
def run_minizinc(check_file, data):
    """One MiniZinc run. True if the model has a solution, False if it has none."""
    run = subprocess.run(
        ["minizinc", "--solver", "gecode", str(check_file), "-D", data],
        capture_output=True, text=True, check=True)
    if "=====UNSATISFIABLE=====" in run.stdout:
        return False
    if "----------" in run.stdout:
        return True
    raise RuntimeError(run.stdout + run.stderr)


def check_a(S):
    """Part A: background + the requests of S has a solution?"""
    return run_minizinc(HERE / "partA" / "check.mzn", "KEPT={" + ",".join(S) + "};")


def check_b(S, who="XAI1", banned=()):
    """Part B: facts + the wishes of S (+ the lecture `who` outside the slots `banned`)."""
    data = f"KEPT={{{','.join(S)}}};WHO={who};BANNED={{{','.join(map(str, banned))}}};"
    return run_minizinc(HERE / "partB" / "check_b.mzn", data)


class Oracle:
    """Wraps a check, sorts each set by importance, and records every check."""
    def __init__(self, ranking, check):
        self.ranking, self.check, self.log = ranking, check, []

    def __call__(self, S):
        S = sorted(S, key=self.ranking.index)
        answer = self.check(S)
        self.log.append((S, answer))
        return answer


# ---------------------------------------------------------------------------------------------
# The four algorithms. `consistent(S)` = "S has a solution?" (one MiniZinc run).
# ---------------------------------------------------------------------------------------------
def deletion(C, consistent):
    S = list(C)
    for c in list(S):
        T = [d for d in S if d != c]
        if not consistent(T):      # c is not needed
            S = T
    return S                       # a MUS


def grow(C, consistent):
    S = []
    for c in C:
        if consistent(S + [c]):
            S = S + [c]
    return S                       # an MSS


def quickxplain(C, B, consistent, changed):
    # changed=False: B was already checked by the caller (it has a solution)
    if changed and not consistent(B):
        return []                                  # rule 1
    if len(C) == 1:
        return list(C)                             # rule 2
    C1, C2 = C[:len(C) // 2], C[len(C) // 2:]      # rule 3
    D2 = quickxplain(C2, B + C1, consistent, True)
    D1 = quickxplain(C1, B + D2, consistent, bool(D2))
    return D1 + D2


def fastdiag(C, K, consistent, changed):
    # changed=False: K was already checked by the caller (no solution)
    if changed and consistent(K):
        return []
    if len(C) == 1:
        return list(C)
    C1, C2 = C[:len(C) // 2], C[len(C) // 2:]
    D1 = fastdiag(C1, [c for c in K if c not in C2], consistent, True)
    D2 = fastdiag(C2, [c for c in K if c not in D1], consistent, bool(D1))
    return D1 + D2


def run_four(ranking, check):
    """The four algorithms on one ranking. Returns {name: (result, log of the checks)}."""
    out = {}
    o = Oracle(ranking, check)                     # deletion: least important removed first
    out["deletion"] = (deletion(ranking[::-1], o), o.log)
    o = Oracle(ranking, check)                     # grow: most important kept first
    out["grow"] = (grow(ranking, o), o.log)
    o = Oracle(ranking, check)
    assert not o(ranking), "the full set must have no solution"      # check 1
    out["quickxplain"] = (quickxplain(ranking, [], o, False), o.log)
    o = Oracle(ranking, check)
    assert not o(ranking), "the full set must have no solution"      # check 1
    out["fastdiag"] = (fastdiag(ranking, ranking, o, False), o.log)
    return out


def show_trace(log):
    for i, (S, answer) in enumerate(log, 1):
        print(f"  {i:2d} {' '.join(S):62s} {'solution' if answer else 'no solution'}")


# ---------------------------------------------------------------------------------------------
# Part A: instance 12
# ---------------------------------------------------------------------------------------------
RANKING_A = "r11 r12 r10 r1 r13 r14 r5 r2 r8 r3 r6 r4 r9 r7".split()   # most important first
MCSES_A = ["r6", "r3 r9", "r5 r9 r12", "r8 r9 r12", "r9 r10 r12",
           "r8 r9 r13 r14", "r7 r9 r10 r13 r14"]                       # found with mcs.mzn


def check_mcses(consistent):
    """M is an MCS if the rest has a solution and adding back any request of M gives none."""
    for text in MCSES_A:
        M = text.split()
        rest = [r for r in RANKING_A if r not in M]
        ok = consistent(rest) and all(not consistent(rest + [r]) for r in M)
        print(f"MCS {{{', '.join(M)}}}: {'OK' if ok else 'WRONG'}")


def part_a(consistent=check_a):
    print("=== Part A (instance 12) ===")
    check_mcses(consistent)
    for name, (res, log) in run_four(RANKING_A, consistent).items():
        print(f"\n{name}: {{{', '.join(sorted(res, key=RANKING_A.index))}}} in {len(log)} checks")
        if name == "grow":
            print("  MCS:", [r for r in RANKING_A if r not in res])
        show_trace(log)


# ---------------------------------------------------------------------------------------------
# Part B: AIDAMS weekly timetable
# ---------------------------------------------------------------------------------------------
RANK1 = "r7 r3 r6 r4 r5 r2 r1 r11 r10 r9 r8 r12".split()   # chosen by the client
RANK2 = "r9 r8 r12 r1 r2 r10 r11 r5 r4 r6 r3 r7".split()   # not chosen
# decision -> (lecture, slots of the decision); "the decision is false" = the lecture avoids them
DECISIONS = {"SE1 is on Wednesday": ("SE1", [5, 6]),
             "DB is on Wednesday afternoon": ("DB", [6])}


def part_b(consistent=check_b):
    print("=== Part B (AIDAMS timetable) ===")
    for name, rank in (("ranking 1 (client)", RANK1), ("ranking 2 (not chosen)", RANK2)):
        res = run_four(rank, consistent)
        print(f"\n{name}")
        for alg, (r, log) in res.items():
            print(f"  {alg:12s} {sorted(r, key=rank.index)}  ({len(log)} checks)")
        if rank is RANK1:
            kept = [r for r in rank if r not in res["fastdiag"][0]]    # wishes of the final timetable
    print("\nkept wishes (ranking 1):", kept)
    for text, (who, banned) in DECISIONS.items():
        ok = lambda S: consistent(S, who, banned)       # "wishes + not-decision" has a solution?
        o = Oracle(kept, ok)
        assert not o(kept), "the kept wishes must force the decision"   # check 1
        axp = quickxplain(kept, [], o, False)           # minimal set that forces the decision
        n1 = len(o.log)
        o = Oracle(kept, ok)
        assert not o(kept)                              # check 1
        cxp = fastdiag(kept, kept, o, False)            # minimal set to relax so it can change
        n2 = len(o.log)
        print(f"{text}: AXp {sorted(axp, key=kept.index)} ({n1} checks), "
              f"CXp {sorted(cxp, key=kept.index)} ({n2} checks)")


if __name__ == "__main__":
    which = sys.argv[1].upper() if len(sys.argv) > 1 else "AB"
    if "A" in which:
        part_a()
    if "B" in which:
        part_b()

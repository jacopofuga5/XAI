# Explain my Planner (AI-CS4011, CentraleSupélec)

Project by Jacopo Fuga and Ulysse Macé. It explains why a planner cannot satisfy all requests: it finds the conflicts (MUSes), the repairs (MCSes) and the preferred ones, and explains two decisions.

- **Part A**: instance 12 (6 talks, 14 requests r1–r14).
- **Part B**: our own case, the AIDAMS weekly timetable (8 lectures, 10 slots, 12 wishes r1–r12).

## Where to look

| What | Where |
|---|---|
| Full report (models, results, traces, explanations) | `project_XAI.pdf` |
| Part A MiniZinc | `partA/` |
| Part B MiniZinc | `partB/` |
| The four algorithms in Python | `algorithms.py` |

## MiniZinc files (same roles in both parts)

| Part A | Part B | Role |
|---|---|---|
| `model.mzn` | `model_b.mzn` | Model: hard constraints plus one switch `on[r]` per request |
| `mus.mzn` | `mus_b.mzn` | Input of **findMUS**: every request is switched on and named |
| `check.mzn` | `check_b.mzn` | One consistency check, used by the Python algorithms |
| `mcs.mzn` | `mcs_b.mzn` | MCSes computed from the MUSes (minimal hitting sets) |

Keep each `mus` / `check` / `mcs` file in the same folder as its model, because they `include` it.

### Finding the MUSes (MiniZinc IDE)

1. Open `mus.mzn` (or `mus_b.mzn`) and choose the solver **findMUS**.
2. In *Extra configuration parameters* add: Find all MUSes, Number of MUSes to find = 100, Treat constraints with name annotations as foreground, Print MUSes in a more human readable format.
3. Run. Part A gives 6 MUSes.

From the terminal: `minizinc --solver findMUS -n 100 -g --named-only mus.mzn`.

### MCSes

Run `mcs.mzn` (or `mcs_b.mzn`) with Gecode and ask for all solutions.

## Python algorithms

`algorithms.py` contains deletion, grow, QuickXplain and FastDiag, with comments explaining each one.
Each consistency check calls MiniZinc on `check.mzn` / `check_b.mzn`, so MiniZinc must be installed and `minizinc` must be on the path.

```
python3 algorithms.py A     # Part A: the four algorithms on instance 12
python3 algorithms.py B     # Part B: rankings and the two decisions
```

Results are printed with the number of consistency checks. QuickXplain and FastDiag count the first check of the whole set as check 1, as in the lectures.

| Algorithm | Returns | Idea |
|---|---|---|
| Deletion | preferred conflict | remove requests from the least important one |
| Grow | preferred conflict | add requests from the most important one |
| QuickXplain | preferred conflict (MUS) | divide and conquer |
| FastDiag | preferred repair (MCS) | divide and conquer |

For a decision, the same algorithms explain it: QuickXplain gives an abductive explanation (AXp), FastDiag a contrastive one (CXp).

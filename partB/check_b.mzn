% one consistency check: only the wishes in KEPT are on; optionally lecture WHO may not use the slots in BANNED
include "model_b.mzn";
set of REQ: KEPT;
LEC: WHO;
set of int: BANNED;
constraint forall(r in KEPT)(on[r]);
constraint forall(s in BANNED)(x[WHO] != s);
solve :: int_search(x, input_order, indomain_min) satisfy;   % first solution = smallest slots
output ["\(x)\n"];

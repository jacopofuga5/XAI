% One consistency check: only the requests in KEPT are switched on
include "model.mzn";
set of REQ: KEPT;
constraint forall(r in KEPT)(on[r]);
solve satisfy;

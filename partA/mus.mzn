% A2: every request switched on through a named constraint (input of findMUS)
include "model.mzn";
array[REQ] of var 0..1: s;
array[REQ] of var 0..1: t;
constraint forall(r in REQ)(on[r] = (s[r] = 1));
constraint forall(r in REQ)((s[r] + t[r] = 2) :: "\(r)");   % named: forces s = 1, so on[r] = true
solve satisfy;

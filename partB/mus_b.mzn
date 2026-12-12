% every wish switched on through a named constraint (input of findMUS)
include "model_b.mzn";
array[REQ] of var 0..1: s;
array[REQ] of var 0..1: u;
constraint forall(r in REQ)(on[r] = (s[r] = 1));
constraint forall(r in REQ)((s[r] + u[r] = 2) :: "\(r)");   % named: forces s = 1, so on[r] = true
solve satisfy;

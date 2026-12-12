% A2: MCSes = minimal hitting sets of the MUSes
enum REQ = {r1, r2, r3, r4, r5, r6, r7, r8, r9, r10, r11, r12, r13, r14};

int: k = 6;                                   % number of MUSes found by findMUS
array[1..k] of set of REQ: MUS = [
  {r6, r9},
  {r3, r6, r12, r13},
  {r3, r6, r12, r14},
  {r3, r5, r6, r8, r10},
  {r3, r6, r7, r8, r12},
  {r3, r6, r8, r10, r12}];

array[REQ] of var bool: h;                    % h[r]: r belongs to the hitting set

% hitting: every MUS loses at least one request
constraint forall(i in 1..k)(exists(r in MUS[i])(h[r]));

% minimality: every chosen r is the only chosen element of some MUS
constraint forall(r in REQ)(
  h[r] -> exists(i in 1..k where r in MUS[i])(
            forall(s in MUS[i] where s != r)(not h[s])));

solve satisfy;
output [ "MCS:" ] ++ [ " \(r)" | r in REQ where fix(h[r]) ] ++ [ "\n" ];

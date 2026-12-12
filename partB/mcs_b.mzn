% MCSes of Part B = minimal hitting sets of the MUSes found by findMUS
enum REQ = {r1, r2, r3, r4, r5, r6, r7, r8, r9, r10, r11, r12};
int: k = 12;
array[1..k] of set of REQ: MUS = [
  {r8, r9}, {r3, r9, r12}, {r4, r5, r7, r8},
  {r1, r4, r7, r8, r12}, {r1, r4, r7, r9, r12}, {r1, r4, r7, r11, r12},
  {r1, r4, r8, r11, r12}, {r1, r4, r9, r11, r12}, {r2, r4, r7, r8, r11},
  {r1, r4, r7, r8, r10, r11}, {r2, r4, r7, r9, r11, r12}, {r4, r7, r9, r10, r11, r12}];

array[REQ] of var bool: h;
constraint forall(i in 1..k)(exists(r in MUS[i])(h[r]));                     % hits every MUS
constraint forall(r in REQ)(                                                 % minimal
  h[r] -> exists(i in 1..k where r in MUS[i])(forall(s in MUS[i] where s != r)(not h[s])));
solve satisfy;
output [ "MCS:" ] ++ [ " \(r)" | r in REQ where fix(h[r]) ] ++ [ "\n" ];

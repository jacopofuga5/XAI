% Instance 12: background + one switch per request (no solve item)
include "alldifferent.mzn";

enum TALK = {A, B, C, D, E, F};
array[TALK] of var 1..6: slot;
constraint alldifferent(slot);                      % one talk per slot

% y[PQ] = 1 if talk P is before talk Q
enum PAIR = {BC, BD, BF, CF, AC, AF, AE, CE, DE};
array[PAIR] of TALK: first  = [B, B, B, C, A, A, A, C, D];
array[PAIR] of TALK: second = [C, D, F, F, C, F, E, E, E];
array[PAIR] of var 0..1: y;
constraint forall(p in PAIR)(slot[second[p]] - slot[first[p]] >= 1 - 6*(1 - y[p]));
constraint forall(p in PAIR)(slot[first[p]] - slot[second[p]] >= 1 - 6*y[p]);

% m[t] = 1 if talk t is in the morning
array[TALK] of var 0..1: m;
constraint forall(t in TALK)(slot[t] <= 6 - 3*m[t]);
constraint forall(t in TALK)(slot[t] >= 4 - 3*m[t]);

var 0..1: z;                                        % used only by r4

enum REQ = {r1, r2, r3, r4, r5, r6, r7, r8, r9, r10, r11, r12, r13, r14};
array[REQ] of var bool: on;

constraint on[r1]  -> y[BC] + y[BD] >= 1;
constraint on[r2]  -> slot[D] >= 1 + 5*y[AF];
constraint on[r3]  -> y[BF] + y[CF] <= 1;
constraint on[r4]  -> slot[D] = 1 + 5*z;
constraint on[r5]  -> m[D] + m[E] <= 1;
constraint on[r6]  -> y[BC] + y[BF] = 1;
constraint on[r7]  -> m[D] + m[A] <= 1;
constraint on[r8]  -> m[F] + m[B] <= 1;
constraint on[r9]  -> y[BC] - y[CF] = 0;
constraint on[r10] -> y[AC] - y[CF] <= 0;
constraint on[r11] -> m[D] + m[C] <= 1;
constraint on[r12] -> slot[E] >= 1 + 5*y[BC];
constraint on[r13] -> y[CE] + y[DE] <= 1;
constraint on[r14] -> slot[D] >= 1 + 5*y[AE];

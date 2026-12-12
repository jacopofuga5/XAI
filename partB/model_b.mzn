% Part B - AIDAMS weekly timetable: facts + one named switch per wish
include "alldifferent.mzn";

enum LEC = {XAI1, XAI2, ML1, ML2, SE1, SE2, DB, SM};
array[LEC] of var 1..10: x;   % slot: 1 = Mon morning, 2 = Mon afternoon, ..., 10 = Fri afternoon
array[LEC] of var 1..5: d;    % day of the lecture (1 = Monday)

% facts (no switch: always kept)
constraint alldifferent(x);                                  % H1
constraint forall(i in LEC)(x[i] != 8);                      % H2: Thursday afternoon closed
constraint forall(i in LEC)(d[i] = (x[i] + 1) div 2);
constraint d[XAI1] < d[XAI2];                                % H3: two lectures of a course
constraint d[ML1] < d[ML2];                                  %     on different days, in order
constraint d[SE1] < d[SE2];

% wishes: one switch each (morning = odd slot)
enum REQ = {r1, r2, r3, r4, r5, r6, r7, r8, r9, r10, r11, r12};
array[REQ] of var bool: on;

constraint on[r1]  -> (x[XAI1] mod 2 = 1 /\ x[XAI2] mod 2 = 1);
constraint on[r2]  -> d[XAI1] >= 2;
constraint on[r3]  -> d[ML2] <= 2;
constraint on[r4]  -> d[SE1] >= 3;
constraint on[r5]  -> d[SE2] - d[SE1] >= 2;
constraint on[r6]  -> x[DB] mod 2 = 0;
constraint on[r7]  -> d[SM] = 5;
constraint on[r8]  -> forall(i in LEC)(x[i] <= 9);
constraint on[r9]  -> forall(i in LEC)(x[i] >= 2);
constraint on[r10] -> x[ML1] < x[XAI1];
constraint on[r11] -> x[SE1] < x[DB];
constraint on[r12] -> (x[ML1] mod 2 = 1 /\ x[ML2] mod 2 = 1);

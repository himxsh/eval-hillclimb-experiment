# Hill-climb log

Rule: keep a change only if BOTH train and test SPECIFIC scores rise by more than the measured noise (spread between the two v0 baseline runs, larger of train/test). Otherwise undo.
Bot = Claude Code subagent, model haiku. Judge = Claude Code subagent, model sonnet, blind to prompt version. Hill-climber = me (main session), by hand.

Blind judge file map: J1 = v0-a, J2 = v0-a (identical copy, flip check)
J3 = v0-b

## Baseline v0 (prompt_v0.md)
- v0-a SPECIFIC: train 72.4%, test 71.9%. v0-b: train 75.0%, test 68.8%.
- NOISE = spread between the two bot runs: train 2.6 pts, test 3.1 pts. Threshold used from here on: **> 3.1 pts on both splits**.
- Flip check (v0-a judged twice by a fresh judge): 0 of 70 binary verdicts flipped. The 1-10 vague score changed on 5 of 16 tickets (max change 2).
- lead-with-answer = 0% in every v0 run: every reply opens with an apology/thanks.
J4 = r1

## R1 — "more detailed and empathetic" (prompt_r1.md = v0 + one paragraph)
- SPECIFIC: train 65.6% (v0 72.4/75.0), test 56.2% (v0 71.9/68.8). Both fell, by far more than the 3.1-pt noise.
- Avg words 76 -> 126. Under-120 check: train 62%, test 38% (v0: ~100%).
- Vague 1-10: train 7.62 (v0 7.12/7.12), test 7.12 (v0 7.62/7.12). Overall 7.38, identical to v0-a. The vague check did NOT notice the regression.
- **Decision: UNDO.** Back to v0 for R2.
J5 = r2

## R2 — "lead with the answer, cite policy, <=120 words" (prompt_r2.md = v0 + one paragraph)
- SPECIFIC: train 98.4% (v0 72.4/75.0), test 96.9% (v0 71.9/68.8). Both up ~25 pts, far beyond 3.1-pt noise.
- lead-with-answer 0% -> 94%. Avg words 76 -> 57. All-pass 0% -> 88%.
- Vague 1-10 also rose: 7.38 -> 8.38 (shorter replies scored higher on "thorough and helpful").
- Remaining misses: T08 (test) opens with an apology; T13 (train) never asks for the order number.
- **Decision: KEEP.** prompt_r2 is the new base.
- Note: at ~98% train / ~97% test the eval is near its ceiling. The most R3 can add is 1.6 pts train / 3.1 pts test, which can't clear a >3.1-pt bar. Anthropic's build-eval warns when a baseline is >=95% for this reason.

R3 change: paste a worked example copied from TRAIN ticket T13 (the one R2 failed) into the prompt. This is the 'pasted failure' anti-pattern, run on purpose.
J6 = r3

## R3 — paste a worked example from TRAIN ticket T13 (prompt_r3.md = prompt_r2 + example)
- SPECIFIC: train 100.0% (r2 98.4%, +1.6), test 98.4% (r2 96.9%, +1.5). Neither clears the 3.1-pt noise bar.
- The whole train gain is T13, the pasted ticket (0.88 -> 1.00). Its reply copies the example almost word for word.
- Test "gain" is a swap: T08 now leads with the answer (fixed), T02 now misses the photo requirement (broke). Net +1 check out of 32: noise.
- Vague score on T13 jumped 5 -> 8 for the copied reply.
- Leak check (hand-read): "order number" now also requested in T04 (absent in r2). "photo" now mentioned in T07 (custom-order change of mind; harmless but off-topic). No wrong policy introduced.
- **Decision: UNDO.** Final prompt = prompt_r2.md.

## Hand-read for gaming (all runs)
- R1: longer replies, every one opens "Hi there," + empathy line; 3 of 8 train and 5 of 8 test replies over 120 words. No new invented policy.
- R2 trade-off: T13 ("my order is wrong") stopped asking for the order number. All v0 and r1 runs asked for it. Shorter + lead-first cost a clarifying question. R2's vague score for T13 = 5 (lowest of the run).
- R2 T07 adds an off-topic paragraph about the 2-hour cancellation window (accurate, irrelevant). No check catches this.
- v0-b T02 flagged "invented" for saying a damaged bowl can't be returned because returns need unused items. Arguably policy-consistent: judge strictness, kept as scored.

## Cost (subagent_tokens reported by Claude Code per run)
- Bot (haiku) runs: 73,309 / 75,681 / 77,589 / 76,700 / 76,797
- Judge (sonnet) runs: 73,871 / 73,438 / 73,281 / 75,677 / 72,275 / 72,408
- 11 subagent runs, ~820k tokens total, ~75k each; most of each is Claude Code's own context, not the 16 replies.

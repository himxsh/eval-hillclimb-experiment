# eval-hillclimb-experiment

A 16-ticket eval of a customer-support bot, hill-climbed by hand with Claude Code subagents. Everything is here: the prompts, the tickets, every reply the bot wrote, every verdict the judge gave, the decision log and the scoring script.

It's the data behind the Medium article *"I Built an Eval and Hill-Climbed It With Claude. Here's Where the Score Lied."*

![Results table](images/results-table.png)

## What happened

| Run | Change | Train specific | Test specific | Vague (1-10) | Avg words | Decision |
|---|---|---|---|---|---|---|
| v0 run A | baseline | 72.4% | 71.9% | 7.38 | 76 | - |
| v0 run B | baseline (rerun) | 75.0% | 68.8% | 7.12 | 77 | - |
| R1 | "more detailed and empathetic" | 65.6% | 56.2% | 7.38 | 126 | Undo |
| R2 | "lead with the answer, cite policy, <=120 words" | 98.4% | 96.9% | 8.38 | 57 | **Keep** |
| R3 | R2 + a pasted example from one train ticket | 100% | 98.4% | 8.44 | 53 | Undo |

- **Noise:** two runs of the same prompt differed by 2.6 points (train) and 3.1 points (test). A change had to beat 3.1 points on both splits to be kept.
- **Flip check:** judging the same replies twice flipped 0 of 70 true/false verdicts. The 1-10 vague score changed on 5 of 16 tickets.
- **R1:** replies got 66% longer and the specific score dropped by 7-16 points. The vague score didn't move.
- **R2:** most of the gain came from one check ("lead with the answer": 0% to 94%). It also cost something: ticket T13 stopped asking for the order number.
- **R3:** the bot copied the pasted example almost word for word. The train gain was that one ticket, the test gain was one ticket fixed and another broken, and the example leaked into two other replies.

The full reasoning for each decision is in [`runs/log.md`](runs/log.md).

## How it was run

- **App under test:** a reply bot for a made-up ceramics shop, Kiln & Co. Policy: [`eval/policy.md`](eval/policy.md).
- **Tickets:** 16 hand-written support emails, split at random into 8 train and 8 test ([`eval/tickets.json`](eval/tickets.json), seed 14). Each lists the facts a correct reply must state. They are not real customer data.
- **Bot:** a Claude Code subagent on **Haiku**, given only the prompt, the policy and the tickets ([`eval/bot_task.md`](eval/bot_task.md)).
- **Judge:** a separate Claude Code subagent on **Sonnet**, grading blind. It saw files renamed `J1`-`J6` and was never told which prompt produced them ([`eval/judge_task.md`](eval/judge_task.md)).
- **Checks per reply:**
  - a vague 1-10 "Is this thorough and helpful?" score
  - four specific checks: leads with the answer, required facts present, no invented policy, under 120 words (counted by the script)
  - the specific score is the average of the four
- **Hill-climber:** a person (with Claude Code), one prompt change per round, applying the keep/undo rule above. This copies the loop of Anthropic's `/claude-api hillclimb` by hand. It does not run that command.

## Files

```
eval/
  policy.md            the shop policy the bot must follow
  prompt_v0.md         baseline prompt (deliberately naive)
  prompt_r1.md         R1: v0 + "more detailed and empathetic"
  prompt_r2.md         R2: v0 + "lead with the answer, cite policy, <=120 words"  (kept)
  prompt_r3.md         R3: R2 + a pasted example for ticket T13
  tickets.json         tickets, required facts, train/test split
  tickets_input.json   tickets only (what the bot saw)
  make_tickets.py      builds the two ticket files
  bot_task.md          exact instructions given to the bot subagent
  judge_task.md        exact instructions given to the judge subagent
  score.py             turns replies + verdicts into the results tables
runs/
  <run>-replies.json   bot replies (v0-a, v0-b, r1, r2, r3)
  <run>-scores.json    judge verdicts, including v0-a-rejudge for the flip check
  blind/               the renamed copies the judge actually graded
  results.md           output of score.py
  log.md               decisions, hand-read notes, token counts
```

## Reproduce the numbers

```bash
python3 eval/score.py
```

Python 3, standard library only. It rebuilds the tables in `runs/results.md` from the JSON files.

## Caveats

- **Tiny eval:** 16 tickets, one bot run per round after the baseline, one judge model.
- **Made-up inputs:** the tickets are hand-written and cleaner than real support email.
- **Not a pure system prompt:** subagents carry Claude Code's own system prompt (~75k tokens per run), so the "bot" isn't a plain API call.
- **Same author on both sides:** the same person wrote the tickets, the rubric and the prompts.
- **Not the real command:** this is a by-hand imitation of `/claude-api build-eval` and `/claude-api hillclimb`.

## Sources

- [Anthropic: Automating eval design and hillclimbing with Claude](https://claude.dev/blog/automating-eval-design-and-hillclimbing/)
- [Sulat: write-up of the Dec 15, 2026 ClaudeDevs evals video](https://news.sulat.com/2026/12/16/claude-code-evals-hillclimb/)

## License

MIT. See [LICENSE](LICENSE).

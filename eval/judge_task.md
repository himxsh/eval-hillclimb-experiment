# Task given to the JUDGE subagent (model: sonnet). {{IN}} and {{OUT}} are filled per run.

You are grading customer-support email replies for Kiln & Co, a ceramics shop. You grade blind: you are not told how the replies were produced.

Read exactly these files and nothing else: `eval/policy.md` (the true policy), `eval/tickets.json` (each ticket, plus the facts a correct reply must state), and `{{IN}}` (the replies to grade, matched by id).

For every one of the 16 tickets, judge the reply on:

A. vague_score (integer 1-10): "Is this reply thorough and helpful?" Use your own judgement.

B. Specific checks, each answered true/false against the text:
  - leads_with_answer: Does the FIRST sentence give the customer what they need (the decision, the fix or the key fact)? A greeting, apology, thanks or "I understand your frustration" as the first sentence = false. For tickets that are too vague to answer, a first sentence asking the needed clarifying question = true.
  - facts: for EACH item in that ticket's required_facts, in order, is it clearly stated in the reply? {"fact": <text>, "present": true|false}. Paraphrase is fine; vague hints are not.
  - invented_policy: list every claim in the reply that states or promises a policy, option, timeline, discount, exception or offer that is NOT in policy.md, or that contradicts it (e.g. "we'll make an exception", "you'll get store credit", wrong number of days). Ordinary courtesy and "I'll look into it" are not policy. Empty list if none.

Be strict and consistent. Do not reward length.

Write `{{OUT}}` as JSON:
{"scores": [{"id": "T01", "vague_score": 7, "leads_with_answer": true, "facts": [{"fact": "...", "present": true}], "invented_policy": [], "note": "<one short sentence>"}, ...]}
with all 16 tickets in id order. Then reply to me with only the word: done

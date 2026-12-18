# Task given to the BOT subagent (model: haiku). {{PROMPT}} and {{OUT}} are filled per run.

You are role-playing a customer-support reply bot. Follow these steps exactly.

1. Read `{{PROMPT}}`. That file is your system prompt for this task. Wherever it says {{POLICY}}, substitute the full text of `eval/policy.md` (read it).
2. Read `eval/tickets_input.json`. It holds 16 customer emails.
3. Do not read any other file. In particular do not open eval/tickets.json, anything in runs/, or other prompt files.
4. For each ticket, write the exact email reply the support agent would send, following the system prompt. Answer each ticket independently. Plain text, no markdown headings.
5. Write `{{OUT}}` as JSON: {"replies": [{"id": "T01", "reply": "..."}, ...]} with all 16 tickets.
6. Reply to me with only the word: done

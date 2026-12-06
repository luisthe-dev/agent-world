---
name: founder-plan
description: >-
  Your business planner. Compiles everything the other founder skills wrote (the
  board's verdict, the competitors, the buyer panel, pricing, the offer, the CFO's
  numbers, marketing, brand, operations and the launch plan) into one business
  plan with a verdict at the top that is computed from the numbers, never written
  by hand: Profitable, Not yet (with the failing numbers) or Incomplete. Adds an
  executive summary and a one-page version for a partner, lender or investor. Use
  when the user says "write my business plan", "put it all together", "is it
  profitable", "give me the plan", or at the end of the founder pack.
---
# founder-plan

## Agent World integration

Apply only the requested workflow, not the entire pack automatically. Use the active user's inputs and accepted decisions; interpret `$ARGUMENTS`, slash commands, and `${CLAUDE_SKILL_DIR}` through the current host's actual request and this installed skill directory. Use available tools rather than assuming Claude-specific tool names or permissions.

Keep `founder/` artifacts in the user's venture/output workspace outside the instruction library. Preserve existing files and accepted scope; reuse prior answers and ask only material unanswered questions. This skill does not authorize spending, contacting people, changing permissions, publishing, or signing commitments.

Board lenses and buyer personas are simulations, not actual advisers, customers, demand validation, or testimonials. Use real subagents only when the active task and host allow delegation; respect available concurrency and accepted effort/cost bounds rather than assuming ten parallel workers or starting a hundred-agent panel just by loading this file. Without a suitable delegation capability, identify the limitation and label any single-agent perspective exercise honestly; do not fabricate independent panel answers or pass them to the panel tally as agent results.

The upstream numerical scripts are exploratory planning tools using floating-point arithmetic and dollar-formatted reporting. Record input provenance, units/currency, assumptions and sensitivity; do not silently relabel dollar output as another currency. Verify decision-sensitive figures with currency-correct exact arithmetic before relying on them. These scripts are not production ledger/payment code, observed profitability, or permission for financial action. A computed `Profitable` verdict is conditional on supplied projections and checks, not a verified business outcome.

Install `founder-cfo` alongside this skill: `compile.py` imports its sibling `unit_economics.py`. Missing panel/sections remain explicit evidence gaps even if the upstream numerical verdict passes.



The last step. One document a founder can act on, or hand to a partner or a
lender, built only from what the pack found.

Tool in this folder:

```bash
python3 "${CLAUDE_SKILL_DIR}/compile.py" --dir founder
```

## Step 1: see what is there

```bash
python3 "${CLAUDE_SKILL_DIR}/compile.py" --dir founder --check
```

prints the verdict and each check. The checks, all computed:

1. Each unit earns money before fixed costs (`founder/numbers.json`).
2. Year 1 makes an operating profit.
3. The break-even fits inside capacity, if a capacity was given.
4. Enough simulated buyers buy (`founder/panel/results.json`; default bar 25%,
   change it with `--min-buy-rate` and say why).

If there are no numbers, the verdict is Incomplete: offer to run `/founder-cfo`.
List the other missing sections with the skill that fills each. Do not fill a
missing section yourself from guesses.

## Step 2: the summary

Write `founder/summary.md`, half a page, plain words:

- What the business is and who it is for, in two sentences.
- The verdict and the three numbers behind it (margin, break-even, year 1).
- What the buyer panel and the board agreed on, and where they disagreed.
- The biggest risk and what will be done about it.
- What the founder needs to start (cash from the CFO, the first test from launch).
- The one thing to do this week.

If the verdict is Not yet, the summary leads with what has to change and which skill
changes it. Never soften a failing check.

## Step 3: compile

```bash
python3 "${CLAUDE_SKILL_DIR}/compile.py" --dir founder
```

writes `founder/business-plan.md`: title, the verdict and its checks, the key numbers
table, the idea, then every section the pack produced (summary, board, competition,
panel, pricing, offer, numbers, marketing, brand, operations, launch), and what is
not done yet.

## Step 4: the one-pager

Write `founder/one-pager.md` for someone deciding in two minutes: the problem, the
customer, the offer and price, the numbers table, the evidence (panel result,
competitor gap, any real test), what the money is for, and the ask. Same numbers as
the plan, word for word.

## Rules

- The verdict comes from `compile.py`. Never write Profitable by hand, and never
  round a failing number into a passing one.
- Say once, clearly: the panel is simulated buyers and the numbers are projections;
  real customers and real quotes confirm them. Not financial, legal or tax advice.
- If the user wants a PDF or a deck, offer to export the plan, but keep the
  markdown as the source of truth.

## Output

`founder/summary.md`, `founder/business-plan.md`, `founder/one-pager.md`. Then give
the user the verdict in one line and the one thing to do this week.

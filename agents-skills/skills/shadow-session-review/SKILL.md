---
name: shadow-session-review
description: Record and review paper-only decisions, including abstentions. Compare original verdicts to a replay of frozen evidence and investigate discrepancies, spread spikes, and rule adherence.
---

# Shadow Session Review

The Day Trader owns the decision journal and session review. The Data Specialist owns replay evidence. Before a session, freeze the policy, symbol, playbook, observation cadence, and coverage window. Keep the journal in the permitted research workspace.

1. At each scheduled observation or playbook trigger, record the decision snapshot, original verdict, and rationale before later prices or outcomes are visible. Use the [session replay](../broker-data-quality-and-session-replay/SKILL.md) capture contract. Record every decision, including data gaps, rejected setups, and discretionary stand-asides. Mark missed observation windows explicitly in the session handoff.
2. Replay the captured snapshots after the session. Run the review on the replay report.

```bash
python3 agents-skills/skills/shadow-session-review/scripts/review_session.py --input session-replay.json
```

3. Examine exceptions and stand-aside reasons. A replay-qualified decision that originally stood aside merits review against the original rationale and policy. A profitable move observed afterward is outcome evidence. It cannot establish that a setup qualified when the decision was made. Investigate any original qualification blocked by replay and document the specific rule or evidence gap.
4. Review spread spikes, setup exclusions, and rule adherence. Report decision coverage against the scheduled windows, missing provenance, and the reviewed exceptions. Log later outcomes with their own source and observation times. Use the existing execution-journal skill for filled-trade audits and the Quant Trader's registry for proposed rule changes.

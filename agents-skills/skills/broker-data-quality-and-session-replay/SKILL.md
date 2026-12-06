---
name: broker-data-quality-and-session-replay
description: Validate timestamped broker bid and ask evidence, instrument and risk snapshots, and context availability. Replay one captured symbol and playbook through the existing intraday setup and position sizing helpers.
---

# Broker Data Quality and Session Replay

The Data Specialist owns capture, provenance, and replay. The Day Trader supplies the frozen playbook, thresholds, and policy version. Use an authorized export or capture workflow, or the bundled synthetic fixture when developing locally. Keep raw data private and preserve the original bytes. Use the account access and execution contract for any separate broker request.

## Capture contract

- Create one JSON file per symbol, playbook, and policy version. Set `evidence_kind` to `broker` or `synthetic`. Identify the exact contract symbol and quote source, with broker suffixes preserved.
- Record quote event and receipt times, decision time, bid and ask, and the source and availability time of market context. Use offset-aware ISO 8601 timestamps. Record positively verified calendar coverage. Use a signed time to the nearest relevant release, positive for upcoming and negative for past. Use null only when verified coverage shows no relevant release in the assessed window.
- Freeze the session's quote and risk freshness limits, spread/ATR and reward-to-risk thresholds, blackout length, and relevant factor names. Record factor exposures explicitly, including zeroes. Supply the contract, equity, available margin, costs, FX conversion, and account-wide risk snapshot visible at decision time. Use decimal strings for prices, money, and size. The fixture shows the required fields.
- Preserve the original verdict and rationale alongside the snapshot if a shadow session is being reviewed. Log later outcomes independently. Check clock alignment, capture gaps, and source entitlement when creating a broker-backed session.

To build a session from individual snapshots, initialize a private capture DB using the session JSON fields from the fixture, excluding `decisions`. Record each decision JSON as it happens. The capture helper stamps each receipt with the local UTC clock and prevents rewriting a decision ID. Compare capture time with decision time to detect late entries.

```bash
CAPTURE=agents-skills/skills/broker-data-quality-and-session-replay/scripts/capture_session.py
python3 "$CAPTURE" --db session.sqlite init session-metadata.json
python3 "$CAPTURE" --db session.sqlite record decision.json
python3 "$CAPTURE" --db session.sqlite export > session.json
```

## Run an offline replay

```bash
python3 agents-skills/skills/broker-data-quality-and-session-replay/scripts/replay_session.py \
  --input agents-skills/skills/broker-data-quality-and-session-replay/examples/xauusd-trend-pullback.json
```

Each decision reports `QUALIFIED` or `STAND_ASIDE`, with the stage and reasons. The report includes capture and helper hashes for comparison between runs. Replay validates the supplied evidence and records simulated decisions. Its input is a bounded session capture. Reduce a large tick export to the point-in-time decision snapshots before running it. It assumes the fixed-fractional sizing path and reports data-quality gaps when inputs cannot support a decision.

Pass the JSON report to [shadow-session-review](../shadow-session-review/SKILL.md). Record the session or input hash, data-quality gaps, source limits, and next owner.

# Python Data Analysis and Pipeline Reference

Load the sections needed for the current analysis or implementation milestone.

## Data contracts and provenance

Define grain, primary/business keys, schema, units, timezone, source ownership, refresh cadence, and accepted quality thresholds. Preserve raw inputs and record retrieval time, source version/checksum where feasible, transformations, exclusions, and output location. Distinguish zero, missing, invalid, censored, and unavailable values.

Validate key uniqueness and join cardinality before merging. Reconcile row counts, unmatched records, aggregates, and monetary totals before and after transformations. Handle duplicates through an explicit domain rule. Parse timestamps with explicit timezone handling and retain event and availability times when they differ. Choose exact decimal or integer-subunit representations for financial amounts, following the shared policy for persisted money and wire contracts.

## Python implementation

- Inspect the runtime, manifests, lockfiles, entry points, and existing conventions. Use an isolated environment and record reproducible dependencies in project files.
- Keep reusable logic in functions/modules with clear inputs, outputs, schema expectations, and errors. Use notebooks for exploration and explanation; verify they run in order from a fresh kernel when delivered.
- Keep credentials out of code, notebooks, outputs, and logs. Accept configuration through established project mechanisms and document required names without secret values.
- Use explicit encoding, dtypes, null handling, timezone, and parse rules. Validate external inputs and treat embedded spreadsheet formulas/macros or untrusted serialized objects as data-security concerns before loading them.
- Make writes safely repeatable. Stage outputs and publish atomically where needed; document incremental keys, watermarks, late-arriving records, backfill behavior, and schema evolution for recurring pipelines.
- Log useful counts, durations, and failures with redacted identifiers. Retain enough lineage to diagnose failed batches and prevent duplicate output on retry.

## Scale and cost

Before a full run, estimate bytes read, rows retained, join cardinality, peak memory, and external request volume. Read the [performance-aware-coding skill](../../agents-skills/skills/performance-aware-coding/SKILL.md) for relevant implementation. Select only needed columns, push filters/aggregation to the source where practical, choose suitable columnar storage, and use chunking or streaming when data exceeds memory. Vectorize measured hot paths when appropriate; account for temporary allocations and preserve correctness.

For remote sources, respect rate limits, bound concurrency and retries, and cache only with a defined freshness policy. Benchmark meaningful changes against the same data and environment with comparable repeated measurements. Record elapsed time, resource use, and output equivalence before making performance claims.

## Statistical analysis and modeling

Define metrics, denominators, populations, and sampling assumptions before comparison. Inspect distributions, missingness, subgroup effects, and outliers. Explain the treatment of exclusions and influential records. Report effect sizes, uncertainty, sample sizes, and practical meaning; account for multiple comparisons and selection effects where relevant. Reserve causal language for a defensible identification strategy.

Create splits that respect deployment timing, entities, and dependence. Fit imputation, scaling, feature selection, and other learned preprocessing only on training partitions, using a pipeline when appropriate. Compare against a meaningful baseline, preserve an untouched final evaluation set, and record tuning/search history. Evaluate calibration, subgroup behavior, drift, and decision cost when relevant. Persist feature definitions and evaluation context with model artifacts.

## Trading and time-series research

Use point-in-time membership and information availability. Account for corporate actions, delistings, survivorship, sessions, timezones, and exchange calendars. Establish whether prices and volumes are adjusted and keep return calculations consistent. A signal using a completed bar is available only after that bar closes; model order latency and fills accordingly.

Use chronological validation or walk-forward evaluation and prevent leakage from overlapping labels/windows. Record universe selection and all material parameter trials. Model spread, fees, slippage, liquidity/participation, borrow/funding, contract roll/expiry, partial fills, and rejected orders as applicable. If a bar touches both stop and target and their sequence is unknown, use a documented conservative rule or finer data.

Report net returns and expectancy, sample/trade counts, drawdown, exposure, turnover, relevant baselines, parameter/cost sensitivity, and uncertainty. Document the return series, calendar, risk-free assumption, and annualization convention for risk-adjusted metrics. Separate historical simulation, paper results, and live evidence. Hand the reproducible dataset/code/configuration and limitations to the [Day Trader](../../agents/day_trader_agent_md.md), who owns trading-risk interpretation and action.

## Verification and delivery

Choose checks that address real failure modes: join multiplication, timezone boundaries, missing/duplicate inputs, exact financial reconciliation, train/test contamination, incremental retries, and repeatable outputs. Use synthetic fixtures for edge cases and real authorized data/dependencies for relevant integration evidence; label each source of evidence. Verify charts and tables against computed totals and label axes, units, timezones, populations, and intervals.

Deliver code, dependency files, data dictionary, lineage, requested artifacts, and a short run guide. Record checks run, data period/freshness, assumptions, limitations, and any unavailable dependencies. Route deployment to the owning engineer with scheduling, retry, monitoring, access, and rollback requirements when production work is in scope.

## Official documentation entry points

- [Python documentation](https://docs.python.org/3/) — language, standard library, environments, and exact decimal arithmetic.
- [pandas user guide](https://pandas.pydata.org/docs/user_guide/index.html) — data I/O, joins, missingness, and time-series handling.
- [scikit-learn common pitfalls](https://scikit-learn.org/stable/common_pitfalls.html) — preprocessing consistency, leakage prevention, and reproducibility.

Consult documentation matching the installed environment; resolve new package versions at implementation time.

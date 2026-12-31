> [!IMPORTANT]
> **MANDATORY DIRECTIVE: PERFORMANCE BENCHMARKING, LOAD STRESS & CONCURRENCY AUDITING**
> 1. **Complete Assimilation:** Read this technical reference before executing load tests, concurrency benchmarks, or memory leak audits.
> 2. **SLA Enforcements:** Assert strict latency ceilings ($p95 \le 200\text{ms}$) and zero error rates under standard production peak load.

# Performance QA, k6 Load Testing & Concurrency Benchmarking

---

## 1. k6 Performance Testing Scenarios

```javascript
import http from 'k6/http';
import { check, sleep } from 'k6';

export const options = {
  stages: [
    { duration: '30s', target: 50 },  // Ramp-up to 50 virtual users (VUs)
    { duration: '1m', target: 200 },  // Peak traffic load
    { duration: '30s', target: 500 },  // Stress spike to test auto-scaling
    { duration: '30s', target: 0 },    // Ramp-down
  ],
  thresholds: {
    http_req_duration: ['p(95)<200', 'p(99)<500'], // 95% of requests under 200ms
    http_req_failed: ['rate<0.01'],                 // Error rate < 1%
  },
};

export default function () {
  const params = {
    headers: {
      'Content-Type': 'application/json',
      'Authorization': 'Bearer ' + __ENV.TEST_USER_TOKEN,
    },
  };

  const res = http.get(`${__ENV.BASE_URL}/api/v1/wallets/summary`, params);
  check(res, {
    'status is 200': (r) => r.status === 200,
    'latency is acceptable': (r) => r.timings.duration < 300,
  });

  sleep(1);
}
```

---

## 2. Concurrency & Race Condition QA (Double-Spend Simulation)

1. **Test Objective:**
   - Verify that simultaneous requests attempting to debit an account beyond its balance fail gracefully with `409 Conflict` or `422 Unprocessable Entity` rather than double-spending.
2. **Real-Database Harness Contract:**
   - Implement project-owned fixture adapters using the actual schema and application wiring; this is a verification contract, not a runnable fixture library.
   - Seed an isolated authenticated source wallet with exactly 100 minor units, five isolated empty recipient wallets, and a known paired-ledger baseline. Record the currency, bucket balances and conserved total. Clean up only owned fixtures in a finally/teardown step.
   - Start five concurrent transfer requests for 100 minor units each, using the documented JSON amount representation, valid authorization and a **distinct Idempotency-Key for each independent debit attempt**. Use a synchronization point or controlled overlapping transactions where feasible; state when only concurrent request submission was demonstrated.
   - Assert exactly one committed transfer and documented insufficiency/conflict outcomes for the rest. Query persisted state: source available balance is zero, total recipient credit is 100, other buckets are unchanged, and exactly one balanced debit/credit operation is recorded. Compare all monetary totals to the seeded baseline; response counts alone cannot prove conservation.
   - In a **separate replay test**, submit the same operation/key concurrently and after completion; assert one committed effect and replay/in-flight behavior matching the contract. Test changed-payload conflicts and separate-principal key reuse independently.
   - Inject a controlled failure after business commit but before cache finalization; restart/retry with the same key and prove one durable effect. An unknown provider outcome must enter reconciliation with the same provider key, rather than trigger a new debit.
   - Include input validation and authentication failures as separate cases so missing headers or fixtures cannot masquerade as successful concurrency protection.

---

## 3. Memory Leak & Connection Pool Exhaustion Detection

1. **Database Pool Saturation:**
   - Monitor active pool connections during stress runs (`pg_stat_activity` in PostgreSQL).
   - Verify that connections are properly returned to the pool even when requests throw unhandled exceptions or time out.
2. **Node.js Heap Dumps & Memory Profiling:**
   - Execute continuous load for 10 minutes (Soak Test).
   - If RSS memory continuously climbs without plateauing under steady VU count, investigate unclosed event listeners, unmemoized cache dictionaries, or unbounded database cursors.

---

## 4. Production QA Sign-Off Checklist

Before any release branch is approved for deployment, the QA agent must certify:
- [ ] 100% of unit tests pass with zero skips.
- [ ] 100% of API integration contracts conform to OpenAPI definitions.
- [ ] All Playwright E2E suites pass across Chromium, WebKit, and Firefox viewports.
- [ ] Axe-Core accessibility scan reports 0 WCAG 2.1 AA violations.
- [ ] k6 load test meets latency thresholds ($p95 < 200\text{ms}$) under peak load.
- [ ] Concurrency double-spend test passes with zero balance drift.
- [ ] Zero demo/test credentials or fill buttons exist in production UI code.
- [ ] Developer sign-off and independent QA verification cover the same revision. The handoff includes lint, static analysis, and test results.
- [ ] Where external API integrations exist, inbound and outbound records are persisted, credentials are redacted before logging, and each log table has an active automated prune schedule.

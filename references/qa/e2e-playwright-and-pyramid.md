> [!IMPORTANT]
> **MANDATORY DIRECTIVE: TESTING PYRAMID DISCIPLINE, ZERO-FLAKE PLAYWRIGHT & REAL RUNTIMES**
> 1. **Complete Assimilation:** Read this technical reference before authoring test suites, configuring CI test runners, or writing Page Object Models.
> 2. **Critical E2E Fidelity:** Critical user journeys (authentication, checkout, ledger transfers) must exercise real application and database behavior, using official provider sandboxes where available. Apply the unit, integration, and E2E test-double boundaries in the [shared policy](../shared/engineering-and-agent-policy.md).
> 3. **Strict Ban on UI Test Credentials:** Never ship demo credentials, credential hints, or quick-fill controls in production UI. Authorized non-production tests may enter isolated fixture-account credentials through real login forms; keep credentials out of reports, screenshots and production artifacts.

# Quality Assurance: Testing Pyramid, Playwright E2E & Automation Standards

---

## 1. The Production Testing Pyramid Allocation

```
        ▲
       / \
      /E2E\       10% - Critical user journeys (Playwright multi-browser, responsive)
     /─────\
    / Integ \     20% - API contracts, repository persistence, Supertest / Pest
   /─────────\
  /   Unit    \   70% - Domain entities, value models, pure calculations, formatters
 /─────────────\
```

1. **Unit Tests (70%):**
   - High speed, zero network I/O, 100% deterministic.
   - Test domain boundary logic, state transitions, validation schemas, and currency math.
2. **Integration / Contract Tests (20%):**
   - Test repository SQL execution, database migrations, Redis caching, and OpenAPI schemas.
   - Run inside Dockerized test containers (`testcontainers` or ephemeral SQLite/PostgreSQL databases).
3. **End-to-End Tests (10%):**
   - Test complete browser user journeys across Chromium, Firefox, and WebKit (Safari).
   - Test responsive layout switches (Mobile: 375×812, Tablet: 768×1024, Desktop: 1440×900).

---

## 2. Playwright Page Object Model (POM) Architecture

Organize all browser tests using the Page Object Model to isolate selector logic from test assertions:

```
e2e/
├── fixtures/                 # Custom test fixtures, authenticated storage states
├── models/                   # Page Object Models
│   ├── auth.page.ts
│   ├── dashboard.page.ts
│   └── transfer-modal.pom.ts # Standalone modal POM (< 150 lines)
├── tests/
│   ├── auth.spec.ts
│   ├── transfers.spec.ts
│   └── responsive.spec.ts
└── playwright.config.ts      # Multi-browser & viewport matrix configuration
```

### Standalone Modal POM (`e2e/models/transfer-modal.pom.ts`)
```typescript
import { Page, Locator, expect } from '@playwright/test';

export class TransferModalPOM {
  readonly modalContainer: Locator;
  readonly recipientInput: Locator;
  readonly amountInput: Locator;
  readonly confirmButton: Locator;
  readonly successNotice: Locator;

  constructor(private readonly page: Page) {
    this.modalContainer = page.getByRole('dialog', { name: /transfer funds/i });
    this.recipientInput = this.modalContainer.getByLabel(/recipient wallet/i);
    this.amountInput = this.modalContainer.getByLabel(/amount/i);
    this.confirmButton = this.modalContainer.getByRole('button', { name: /confirm transfer/i });
    this.successNotice = this.modalContainer.getByRole('status');
  }

  async submitTransfer(recipient: string, amount: string): Promise<void> {
    await expect(this.modalContainer).toBeVisible();
    await this.recipientInput.fill(recipient);
    await this.amountInput.fill(amount);
    await this.confirmButton.click();
    await expect(this.successNotice).toBeVisible();
  }
}
```

---

## 3. Eliminating Test Flakiness (Zero-Flake Rules)

1. **Strict Prohibition on Hardcoded Delays:**
   - **BANNED:** `await page.waitForTimeout(3000);` or `time.sleep(3)`.
   - **MANDATED:** Use web-first assertions that auto-wait with retry loops:
     ```typescript
     await expect(page.getByRole('heading', { name: /overview/i })).toBeVisible();
     ```
2. **Deterministic Test Data Seeding:**
   - Never rely on data left over from previous test runs.
   - Each test run generates unique UUID entities or isolated database tenant records, cleaning them up in `test.afterEach()`.
3. **Network Idempotency:**
   - Intercept non-deterministic 3rd-party tracking scripts (Google Analytics, Sentry) using `page.route()` to avoid flakiness from external CDN downtime.

---

## 4. Visual Regression & Accessibility Auditing

1. **Axe-Core Automated a11y Scanning:**
   ```typescript
   import { test, expect } from '@playwright/test';
   import AxeBuilder from '@axe-core/playwright';

   test('Dashboard satisfies WCAG 2.1 AA accessibility standards', async ({ page }) => {
     await page.goto('/dashboard');
     const accessibilityScanResults = await new AxeBuilder({ page })
       .withTags(['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa'])
       .analyze();

     expect(accessibilityScanResults.violations).toEqual([]);
   });
   ```
2. **Visual Snapshot Regression:**
   - Capture pixel-perfect snapshots of components across viewports:
     ```typescript
     await expect(page.locator('.stat-card')).toHaveScreenshot('stat-card-active.png', {
       maxDiffPixels: 50,
     });
     ```

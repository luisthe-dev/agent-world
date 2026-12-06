# NestJS Reference: Centralized Notification Dispatcher, BullMQ Queues, Scheduled Jobs, Docker & QA

> **Context Pointer Target:** Loaded by [`nestjs_agent_md.md`](../../agents/nestjs_agent_md.md) when configuring notifications, emails, Redis caching, BullMQ workers, `@nestjs/schedule` cron jobs, security middleware, Docker containers, or Jest/Supertest suites.
> **Live Best-Practice Rule:** Consult official NestJS (`https://docs.nestjs.com/techniques/queues`, `https://docs.nestjs.com/techniques/task-scheduling`), BullMQ (`https://docs.bullmq.io`), for up-to-date syntax.

---

## 1. Centralized Notification & Email Dispatch Engine (`NotificationDispatcherService`)

Never invoke Nodemailer or SMS HTTP clients directly inside controllers or domain services. Route every notification through a centralized **`NotificationDispatcherService`** that strictly obeys runtime Admin settings and user preferences (see [`references/shared/admin-settings-and-tickets.md`](../shared/admin-settings-and-tickets.md)):

1. **Dynamic Runtime Admin Configuration Binding (`PlatformSetting`):**
   - Resolve SMTP transport settings (`host`, `port`, `secure`, `user`, `password`, `fromAddress`, `fromName`, `globalFooterMarkdown`) and active SMS/WhatsApp provider credentials dynamically from cached `PlatformSetting` rows configured in `[ADMIN_PATH]/settings/email-smtp` and `/integrations` (falling back to `ConfigService` `.env` values only when unconfigured).
   - Provide the Admin **"Send Test Email"** diagnostic endpoint (`POST /api/v1/{admin_path}/settings/email-smtp/test`) to verify live SMTP delivery and template rendering.
2. **Strict User Preference Matrix Enforcement (`UserNotificationPreference`):**
   - Check the recipient's saved channel matrix (`email`, `inApp`, `sms`) for the event category before enqueueing jobs.
   - **Mandatory Non-Bypassable Alerts:** Authentication & Security (`OTP`, `Email Verification`, `Password Reset`, `2FA/Step-Up Alerts`, `New Device Login`), Critical Financial & Escrow lifecycle events (`Milestone Funded`, `Deliverable Submitted`, `Escrow Released`, `Payout Sent/Failed`, `Dispute Opened/Resolved`, `Sequential Tax Invoice`), and NDPA/GDPR Privacy confirmations (`Data Export Ready`, `Account Deletion Scheduled`) **must always dispatch** on transactional email and in-app bell regardless of optional marketing/digest opt-outs.
   - **Optional / Digest / Marketing Alerts:** Product updates, onboarding tips, and weekly digests must strictly respect user opt-outs (recording status `SKIPPED_BY_PREFERENCE` if disabled) and include RFC 8058 `List-Unsubscribe` headers.
3. **Multi-Persona Fan-Out & Post-Commit BullMQ Queueing:**
   - Every domain state transition (see [`multi-persona-suites-and-workflows.md`](../shared/multi-persona-suites-and-workflows.md)) must fan out tailored notifications to **all affected personas** (Buyer, Merchant, Organization Finance Manager, and Admin Compliance/Arbitration Desk).
   - Enqueue jobs to dedicated BullMQ queues (`critical-notifications`, `emails-queue`, `webhooks-queue`, `exports-queue`) strictly **after** `prisma.$transaction(...)` resolves, configured with `attempts: 3`, exponential backoff (`{ type: 'exponential', delay: 5000 }`), and deterministic, nonnumeric job IDs without `:` (for example `notification-<SHA256(eventOccurrenceId, recipientId, channel)>`). Assign occurrence IDs in the domain transaction: retries reuse an ID, while a later deliverable submission or other legitimate repeat gets a new ID.
4. **Delivery Observability & Admin Re-Dispatch (`NotificationDispatchLog`):**
   - Log every outbound email, SMS, in-app alert, and merchant webhook in `NotificationDispatchLog` (`recipientId`, `broadcastCampaignId`, `channel`, `category`, `subject`, `status` [`QUEUED`, `SENT`, `FAILED`, `SKIPPED_BY_PREFERENCE`], `providerMessageId`, `errorMessage`, `sentAt`) exposed in `[ADMIN_PATH]/system` and `[ADMIN_PATH]/broadcasts/[id]` with 1-click retry.
5. **Filtered Admin Broadcasts & Newsletter Chunked Engine (`broadcasts-queue`):**
   - Back the `[ADMIN_PATH]/broadcasts` studio with a Prisma dynamic filter builder segmenting audiences by Persona/Role, KYC Tier (`TIER_0/1/2`), Activity/Dormancy, Volume/Plan, and Custom Cohort tags, plus a live audience count endpoint (`POST /api/v1/{admin_path}/broadcasts/estimate`).
   - Enqueue a coordinator job on `broadcasts-queue` that paginates matched recipients in batches of 500 using cursor pagination and routes each recipient through `NotificationDispatcherService`—enforcing `MARKETING_NEWSLETTER` opt-outs (`SKIPPED_BY_PREFERENCE`) and `List-Unsubscribe` headers while delivering `SYSTEM_ANNOUNCEMENT` notices to all matched accounts.

---

## 2. Scheduled Reconciliation, Auto-Release & NDPA/GDPR Retention Jobs (`@nestjs/schedule`)

Implement distributed-lock-guarded (`redlock` / Redis NX lock) scheduled tasks:
1. **Escrow Auto-Release & SLA Escalation (`@Cron('*/10 * * * *')`):**
   - Automatically releases `IN_REVIEW` milestones whose grace countdown has expired with zero active disputes, transferring funds from `lockedEscrowBalance` to `availableBalance` and dispatching multi-party receipts.
   - Triggers SLA breach warnings on support tickets and disputes within 2 hours of deadline.
2. **Daily Double-Entry Ledger & Gateway Reconciliation (`@Cron(CronExpression.EVERY_DAY_AT_MIDNIGHT)`):**
   - Verifies that every wallet's 3-bucket balance (`availableBalance`, `lockedEscrowBalance`, `disputedOrReserveBalance`) matches the exact sum of its immutable `LedgerEntry` rows and alerts the Admin Finance Desk on any mismatch.
3. **NDPA 2023 & GDPR Automated Data Retention Purging (`@Cron(CronExpression.EVERY_DAY_AT_2AM)`):**
   - Purges expired OTPs, revoked refresh tokens, and temporary data-export ZIP archives older than 48 hours.
   - Permanently anonymizes PII on soft-deleted user accounts past their 30-day recovery grace period while preserving anonymized double-entry ledger records required by statutory financial laws.

---

## 3. Security Hardening, Rate Limiting & Containerization

- Enable `helmet()`, strict `CORS_ALLOWED_ORIGINS`, `@nestjs/throttler` (tighter rate limits on `/auth/*`, OTP, `/p/[token]`, and webhook routes), and startup `.env` validation via `ConfigModule.forRoot({ isGlobal: true, validate })`.
- Segregate environment variables: `backend/.env` vs `frontend/.env` must never be clones or duplicates. Private API secrets must never be exposed to the frontend or prefixed with `NEXT_PUBLIC_`.
- Provide a multi-stage `node:alpine` `Dockerfile` (`base`, `development`, `builder` running `npx prisma generate` + `npm run build`, and `production` running as non-root `node` user) and Docker Compose V2+ `docker-compose.yml` (`api`, `worker`, `postgres:alpine`, `redis:alpine` with healthchecks).

---

## 4. Quality Assurance, Multi-Persona E2E Testing & Turnkey Documentation

### Mandatory Verification Gates
1. **Lint & Typecheck:** `npm run lint` and `npm run typecheck` (`tsc --noEmit`) with zero errors.
2. **Unit & Supertest E2E Suite (`npm run test` & `npm run test:e2e`):**
   - **Closed-Loop 5-Persona E2E Flows:** Verify Merchant multi-step creation $\rightarrow$ Counterparty Guest `/p/[token]` funding $\rightarrow$ Buyer deliverable review/dispute $\rightarrow$ Admin Maker-Checker arbitration/payout.
   - **BOLA/IDOR & Guard Isolation Tests:** Prove Buyer cannot alter Merchant payout banks, Tenant A cannot access Tenant B data, `User` JWT fails with `401/403` on `[ADMIN_PATH]` routes, and Step-Up Auth blocks unverified sensitive mutations.
   - **Notification & Preference Tests:** Verify `NotificationDispatcherService` respects `UserNotificationPreference` opt-outs (`SKIPPED_BY_PREFERENCE`), enforces mandatory security/financial/NDPA alerts, and reads runtime `PlatformSetting` SMTP configs.
3. **Turnkey Repository Documentation Suite in `docs/`:**
   - Mandatory documentation must be placed in `<ProjectRoot>/docs/` (NEVER in the root directory):
     - `docs/ARCHITECTURE.md` (System design, data models, auth flow, security boundaries)
     - `docs/DEPLOYMENT_GUIDE.md` (Zero-downtime deployment, environment configuration, SSL, DNS)
     - `docs/SETUP_CHECKLIST.md` (Local dev setup, seed credentials, environment variables, test runners)
     - `docs/TESTING.md` (Test matrix, coverage gates, E2E test scenarios)

---

## 5. Environment Configuration, Key Management & Fail-Fast Schema Validation

To prevent startup crashes and ensure typed configuration access, NestJS applications must enforce strict environment validation:

1. **Exhaustive `.env.example` Template:**
   - Every required key must be declared in `.env.example` with descriptive comments:
   ```ini
   NODE_ENV=development
   PORT=4000
   API_PREFIX=api/v1
   APP_URL=http://localhost:4000
   CORS_ALLOWED_ORIGINS=http://localhost:3000

   # Database & Redis
   DATABASE_URL="postgresql://postgres:postgres@localhost:5432/swissvault_dev?schema=public"
   REDIS_HOST=localhost
   REDIS_PORT=6379
   REDIS_PASSWORD=

   # JWT Secrets & Expirations
   JWT_USER_SECRET=dev-jwt-user-secret-min-32-chars-long
   JWT_USER_EXPIRATION=15m
   JWT_USER_REFRESH_SECRET=dev-jwt-user-refresh-secret-min-32-chars
   JWT_USER_REFRESH_EXPIRATION=7d
   JWT_ADMIN_SECRET=dev-jwt-admin-secret-min-32-chars-long
   JWT_ADMIN_EXPIRATION=15m

   # OAuth
   GOOGLE_CLIENT_ID=
   GOOGLE_CLIENT_SECRET=
   GOOGLE_CALLBACK_URL="http://localhost:4000/api/v1/auth/google/callback"

   # Third-Party Integrations
   PAYSTACK_SECRET_KEY=
   TERMII_API_KEY=
   SMTP_HOST=localhost
   SMTP_PORT=1025
   SMTP_USER=null
   SMTP_PASS=null
   ```
2. **Boot-Time Schema Validation (`class-validator` / `zod`):**
   ```typescript
   // src/config/env.validation.ts
   import { plainToInstance } from 'class-transformer';
   import { IsEnum, IsNumber, IsString, validateSync, MinLength } from 'class-validator';

   enum Environment { Development = 'development', Production = 'production', Test = 'test' }

   export class EnvironmentVariables {
     @IsEnum(Environment) NODE_ENV: Environment = Environment.Development;
     @IsNumber() PORT: number = 4000;
     @IsString() DATABASE_URL: string;
     @IsString() @MinLength(32) JWT_USER_SECRET: string;
     @IsString() @MinLength(32) JWT_ADMIN_SECRET: string;
   }

   export function validate(config: Record<string, unknown>) {
     const validatedConfig = plainToInstance(EnvironmentVariables, config, { enableImplicitConversion: true });
     const errors = validateSync(validatedConfig, { skipMissingProperties: false });
     if (errors.length > 0) {
       throw new Error(`Environment validation failed:\n${errors.toString()}`);
     }
     return validatedConfig;
   }
   ```
3. **Usage via `ConfigService`:**
   - Inject `ConfigService` into domain services; never reference `process.env` directly in business logic.

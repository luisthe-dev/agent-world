# Laravel Reference: Centralized Notification Dispatcher, Horizon Queues, Scheduled Jobs, Docker & QA

> **Context Pointer Target:** Loaded by [`laravel_agent_md.md`](../../agents/laravel_agent_md.md) when implementing notifications, emails, Redis caching, Laravel Horizon queues, scheduled reconciliation/retention commands, Docker containers, or Pest/PHPStan test suites.
> **Live Best-Practice Rule:** Consult official Laravel documentation (`https://laravel.com/docs/horizon`, `https://laravel.com/docs/notifications`, `https://laravel.com/docs/scheduling`) for up-to-date patterns.

---

## 1. Centralized Notification & Email Dispatch Engine (`NotificationDispatcherService`)

Never call `Mail::to(...)` or raw SMS drivers directly inside controllers or domain services. Route every system notification through a centralized **`NotificationDispatcherService`** that strictly enforces runtime settings and user preferences (see [`references/shared/admin-settings-and-tickets.md`](../shared/admin-settings-and-tickets.md)):

1. **Dynamic Runtime Admin Configuration Binding (`PlatformSetting`):**
   - Before dispatching an email or SMS/WhatsApp message, resolve the active transport credentials dynamically from cached `PlatformSetting` keys configured in `[ADMIN_PATH]/settings/email-smtp` and `/integrations` (SMTP host, port, TLS encryption, username, password, `from_address`, `from_name`, global footer markdown, and active SMS/WhatsApp driver), falling back to `.env` only when unset.
   - Support the Admin **"Send Test Email"** diagnostic endpoint (`POST /api/v1/{admin_path}/settings/email-smtp/test`) to verify live SMTP handshake and template rendering immediately.
2. **Strict User Preference Matrix Enforcement (`user_notification_preferences`):**
   - Inspect the recipient's saved channel preferences (`email`, `in_app`, `sms`) for the notification's category before queueing.
   - **Mandatory Non-Bypassable Alerts:** Authentication & Security (`OTP`, `Email Verification`, `Password Reset`, `2FA/Step-Up Changes`, `New Device Login`), Critical Financial & Escrow lifecycle events (`Milestone Funded`, `Deliverable Submitted`, `Escrow Released`, `Payout Sent/Failed`, `Dispute Opened/Resolved`, `Sequential Tax Invoice`), and NDPA/GDPR Privacy confirmations (`Data Export Ready`, `Account Deletion Scheduled`) **must always dispatch** on transactional email and in-app bell regardless of optional preference toggles.
   - **Optional / Digest / Marketing Alerts:** Product updates, onboarding reminders, and weekly digests must strictly respect user opt-outs (logging status `SKIPPED_BY_PREFERENCE` if disabled) and include RFC 8058 `List-Unsubscribe` headers.
3. **Multi-Persona Fan-Out & Post-Commit Queueing:**
   - Every domain state transition (see [`multi-persona-suites-and-workflows.md`](../shared/multi-persona-suites-and-workflows.md)) must fan out tailored notifications to **all affected personas** (Buyer, Merchant, Organization Finance Lead, and Admin Compliance/Arbitration Desk).
   - All notification jobs (`Mailable` / `Notification`) must implement `ShouldQueue` and `ShouldQueueAfterCommit` on dedicated Horizon queues (`critical-notifications`, `emails-queue`, `webhooks-queue`) with `$tries = 3`, `$backoff = [10, 60, 300]`, and deterministic idempotency keys derived from `(event_occurrence_id, recipient_id, channel)`. Assign the immutable occurrence ID in the domain transaction; retries reuse it, while later legitimate repeats receive distinct IDs.
4. **Delivery Observability & Admin Re-Dispatch (`notification_dispatch_logs`):**
   - Record every outbound email, SMS, in-app alert, and merchant webhook in `notification_dispatch_logs` (`recipient_id`, `broadcast_campaign_id`, `channel`, `category`, `subject`, `status` [`QUEUED`, `SENT`, `FAILED`, `SKIPPED_BY_PREFERENCE`], `provider_message_id`, `error_message`, `sent_at`) exposed in `[ADMIN_PATH]/system` and `[ADMIN_PATH]/broadcasts/[id]` with 1-click retry.
5. **Filtered Admin Broadcasts & Newsletter Chunked Engine (`DispatchBroadcastCampaignJob`):**
   - Back the `[ADMIN_PATH]/broadcasts` studio with a query-builder filter service supporting dynamic segmentation by Persona/Role, KYC Tier (`TIER_0/1/2`), Activity/Dormancy, Volume/Plan, and Custom Cohort tags, plus a live count estimator endpoint (`POST /api/v1/{admin_path}/broadcasts/estimate`).
   - Dispatch broadcasts asynchronously via `DispatchBroadcastCampaignJob` using `chunkById(500)` over matched users, routing each recipient through `NotificationDispatcherService` so `MARKETING_NEWSLETTER` campaigns automatically skip opted-out users (`SKIPPED_BY_PREFERENCE`) and attach `List-Unsubscribe` headers while `SYSTEM_ANNOUNCEMENT` notices reach all matched accounts.

---

## 2. Scheduled Reconciliation, Auto-Release & NDPA/GDPR Retention Commands

Register automated console commands in `routes/console.php` (guarded by `withoutOverlapping()` and `onOneServer()`):
1. **Escrow Auto-Release & SLA Escalation (`escrow:process-auto-releases` — Every 5–15 mins):**
   - Releases `IN_REVIEW` milestones whose grace timer has expired with zero active disputes, moving funds from `locked_escrow_balance` to `available_balance` and dispatching multi-party receipts.
   - Sends SLA breach warnings on support tickets and disputes within 2 hours of deadline.
2. **Daily Double-Entry Ledger & Gateway Reconciliation (`ledger:reconcile` — Daily):**
   - Verifies that every wallet's 3-bucket balance matches the exact sum of its immutable `LedgerEntry` rows and flags any discrepancy to the Admin Finance Desk.
3. **NDPA 2023 & GDPR Automated Data Retention Purging (`privacy:prune-retention` — Daily):**
   - Purges expired OTPs, revoked Sanctum tokens, and temporary data-export ZIP archives older than 48 hours.
   - Permanently anonymizes PII on soft-deleted user accounts whose 30-day recovery grace period (`deleted_at <= now()->subDays(30)`) has expired, while preserving anonymized double-entry ledger totals for statutory tax/CBN audits.

---

## 3. Containerization & Production Docker Standards

- Use current Docker Compose syntax (no obsolete `version:` key) and a multi-stage `Dockerfile` (`PHP-FPM Alpine image` or `PHP-FPM Alpine image` with `pdo_pgsql`, `redis`, `pcntl`, `bcmath`, `zip`, `opcache`, `intl`).
- In the `builder` stage, run `php artisan package:discover --ansi` after `composer dump-autoload --optimize --no-dev` and enforce non-root `www-data` permissions on `storage/` and `bootstrap/cache/`.
- Orchestrate isolated containers for `api`, `nginx`, `horizon`, `scheduler` (`php artisan schedule:work`), `postgres` (`postgres:alpine` with healthcheck), and `redis` (`redis:alpine` with healthcheck).

---

## 4. Quality Assurance, Multi-Persona Testing & Turnkey Documentation

### Mandatory Verification Gates
1. **Formatting & Static Analysis:** `./vendor/bin/pint --test` and `./vendor/bin/phpstan analyse --memory-limit=2G` at **Level 8+** with zero errors.
2. **Multi-Persona Feature & Unit Test Suite (`php artisan test --env=testing`):**
   - **Closed-Loop Persona Tests:** Verify complete end-to-end journeys across Merchant creation $\rightarrow$ Counterparty Guest `/p/[token]` funding $\rightarrow$ Buyer approval/dispute $\rightarrow$ Admin Maker-Checker arbitration/payout.
   - **BOLA/IDOR & Guard Isolation Tests:** Prove that a Buyer cannot mutate a Merchant's payout bank, Tenant A cannot read Tenant B's records, `User` tokens return `401/403` on `[ADMIN_PATH]` endpoints, and `SUPPORT_AGENT` admins cannot execute `FINANCE_TREASURY_ADMIN` overrides.
   - **Notification & Preference Tests (`Notification::fake()` / `Mail::fake()`):** Verify that optional alerts respect `user_notification_preferences` opt-outs (`SKIPPED_BY_PREFERENCE`) while mandatory security/financial/NDPA alerts always dispatch using runtime `PlatformSetting` configs.
   - **Ledger Concurrency & Rollback Check:** Verify >= 80% coverage on domain/ledger services and clean `php artisan migrate:rollback && php artisan migrate --seed`.
3. **Synchronized Repository Docs (`docs/`):** Maintain `docs/ARCHITECTURE.md`, `docs/API.md`, `docs/SETUP_CHECKLIST.md`, `docs/TESTING.md`, and `docs/DEPLOYMENT.md`.

---

## 5. Environment Configuration, Key Management & Config Caching Standards

To maintain production stability and security, environment variables must follow these strict rules:

1. **Exhaustive `.env.example` Template:**
   - Every environment variable used anywhere in the codebase must appear in `.env.example` with descriptive commentary and safe defaults for local development.
   ```ini
   # Application Core
   APP_NAME=PocketLock
   APP_ENV=local
   APP_KEY=
   APP_DEBUG=true
   APP_URL=http://localhost:8000

   # Database & Redis
   DB_CONNECTION=pgsql
   DB_HOST=127.0.0.1
   DB_PORT=5432
   DB_DATABASE=pocketlock_dev
   DB_USERNAME=postgres
   DB_PASSWORD=postgres
   REDIS_HOST=127.0.0.1
   REDIS_PASSWORD=null
   REDIS_PORT=6379

   # Authentication & Google OAuth
   SANCTUM_STATEFUL_DOMAINS=localhost:3000
   GOOGLE_CLIENT_ID=
   GOOGLE_CLIENT_SECRET=
   GOOGLE_REDIRECT_URI="${APP_URL}/api/v1/auth/google/callback"

   # Payment Gateway & Third-Party APIs
   PAYMENT_GATEWAY_DEFAULT=paystack
   PAYSTACK_PUBLIC_KEY=
   PAYSTACK_SECRET_KEY=
   PAYSTACK_PAYMENT_URL=https://api.paystack.co
   FLUTTERWAVE_PUBLIC_KEY=
   FLUTTERWAVE_SECRET_KEY=

   # Communications (SMS, Mail)
   TERMII_API_KEY=
   TERMII_SENDER_ID=PocketLock
   MAIL_MAILER=smtp
   MAIL_HOST=mailpit
   MAIL_PORT=1025
   MAIL_USERNAME=null
   MAIL_PASSWORD=null
   MAIL_FROM_ADDRESS="no-reply@pocketlock.ng"
   MAIL_FROM_NAME="${APP_NAME}"
   ```
2. **Strict Prohibition of `env()` in Application Code:**
   - Never call `env('KEY')` outside of files in `config/`. In production, `php artisan config:cache` flattens configurations and completely clears the runtime `getenv()` / `$_ENV` superglobals, returning `null` for all direct `env()` calls.
   - Always map environment variables in `config/*.php` files (e.g., `config/services.php`) and access them via `config('services.paystack.secret_key')`.
3. **Fail-Fast Boot Validation:**
   - In `AppServiceProvider::boot()`, validate that essential keys (`config('app.key')`, `config('database.default')`) are non-empty, preventing silently broken deployments.

# Shared Reference: Admin Desks, Universal Settings, Notification Rules & Support Ticketing

> **Context Pointer Target:** Single Source of Truth loaded by [`laravel_agent_md.md`](../../agents/laravel_agent_md.md), [`nestjs_agent_md.md`](../../agents/nestjs_agent_md.md), [`nextjs_agent_md.md`](../../agents/nextjs_agent_md.md), and [`product_project_manager_agent_md.md`](../../agents/product_project_manager_agent_md.md).

---

## 1. Strict Entity Isolation, Admin RBAC & Maker-Checker Governance

- **Separate `admins` vs. `users` Tables & Guards:** Administrative staff (`admins` table / `Admin` model) and customer/merchant accounts (`users` table / `User` model) must **never** share a database table, ORM model, repository, or authentication guard/JWT secret.
- **Stealth Admin Route Concealment:** Route the admin portal via `ADMIN_PORTAL_PATH` (never `/admin`), omit all admin links from public navigation/sitemaps, return a generic `404 Not Found` on unauthorized visits, and prohibit public admin registration.
- **5-Role Admin RBAC & Maker-Checker Dual Control:**
  - Enforce role scopes on `Admin` accounts: `SUPER_ADMIN`, `FINANCE_TREASURY_ADMIN`, `COMPLIANCE_KYC_OFFICER`, `DISPUTE_ARBITRATOR`, and `SUPPORT_AGENT`.
  - **Maker-Checker Rule for High-Risk Admin Actions:** Manual ledger balance adjustments, manual payout overrides above threshold, fee percentage changes, and AML account unfreezes must require **Step-Up 2FA verification**, a mandatory structured **Audit Reason**, and (when multiple admins exist) **Maker-Checker approval** where a second authorized admin or `SUPER_ADMIN` approves the pending action before execution.

---

## 2. The 8 Mandatory Operational Admin Desks (`[ADMIN_PATH]/*`)

The administrative portal must maintain **100% visual and architectural parity** with customer/merchant dashboards (dual light/dark theme, KPI sparklines, `nuqs` server-paginated tables, dedicated detail pages, and slide-over triage drawers):

1. **Executive KPI Command Center (`/dashboard`):** Real-time GMV, net platform take-rate, VAT collected, active escrow float, DAU/MAU across Buyers and Merchants, cohort retention, and period toggles (`Today`, `7D`, `30D`, `YTD`) with inline sparklines.
2. **User, Merchant & Tenant Management Desk (`/users` & `/users/[id]`):** Paginated search, persona/tier filters (`BUYER`, `MERCHANT`, `TIER_0/1/2`), deep profile inspection, 3-bucket sub-wallet audit (`Available`, `Escrow`, `Reserve`), audit-logged *"View as User"* read-only impersonation, and account freeze/unfreeze controls.
3. **KYC/KYB & AML Compliance Desk (`/kyc`):** Verification queue for Tier 1 (NIN/BVN + NUBAN name-match) and Tier 2 (CAC Certificate, Status Report, TIN, Director IDs) loaded via short-lived pre-signed private storage URLs, plus AML velocity/structuring alert triage with 1-click Approve/Reject and mandatory rejection reason logging.
4. **Financial Ledger, Disbursements & Re-Query Desk (`/transactions` & `/disbursements`):**
   - **Super Admin Re-Query Transactions:** 1-click **"Re-Query Gateway"** button on transaction detail views and table action dropdowns that calls the payment gateway API (Paystack, Stripe) directly to resolve stuck pending/processing states without database edits.
   - **Relational Jump Navigation:** Every entity link must be a clickable anchor with breadcrumb trails (`Transaction` $\rightarrow$ `User` $\rightarrow$ `Wallet` $\rightarrow$ `Dispute`) allowing administrators to jump across related records instantly.
   - **Double-Entry Ledger & Payout Controls:** Live double-entry debit/credit ledger explorer, gateway webhook reconciliation, payout batch queue, failed transfer retry/override controls (guarded by Step-Up 2FA / Maker-Checker), and sequential tax invoice exports.
5. **Dispute & Escrow Arbitration Desk (`/disputes` & `/disputes/[id]`):** Split-view mediation console displaying deliverable files/hashes from private storage, milestone acceptance criteria, buyer/merchant chat & evidence logs, and binding escrow release, full refund, or custom percentage split actions.
6. **Broadcasts, Targeted Notifications & Newsletter Studio (`/broadcasts`, `/broadcasts/new` & `/broadcasts/[id]`):**
   - **Dynamic Audience Filter & Segment Builder:** Filter recipient groups by **Persona/Role** (`ALL_USERS`, `MERCHANTS_ONLY`, `BUYERS_ONLY`, `ORG_OWNERS_ADMINS`), **KYC/KYB Tier** (`TIER_0`, `TIER_1`, `TIER_2`), **Account & Activity State** (`ACTIVE`, `DORMANT_30D`, `HAS_ACTIVE_ESCROW`, `VOLUME_ABOVE_THRESHOLD`), **Subscription Plan Tier**, or **Custom Cohort Tag**.
   - **Live Recipient Estimator (`POST /api/v1/{admin_path}/broadcasts/estimate`):** Displays exact matched audience count and sample recipient preview before sending.
   - **3-Step Multi-Channel Broadcast Wizard (`/broadcasts/new`):**
     - *Step 1 (Audience & Classification):* Select dynamic filters and classify as **`MARKETING_NEWSLETTER`** (strictly excludes users who opted out in `user_notification_preferences` and injects 1-click `List-Unsubscribe` headers/footers) or **`SYSTEM_ANNOUNCEMENT`** (mandatory operational/maintenance/policy/security notice delivered to all matched accounts).
     - *Step 2 (Channels & Rich Composer):* Select channels (`Email` with rich Markdown/HTML editor, `In-App Bell / Banner`, `SMS / WhatsApp` concise template) with dynamic variable tags (`{{first_name}}`, `{{workspace_name}}`, `{{kyc_tier}}`).
     - *Step 3 (Preview, Test & Schedule):* Interactive **"Send Test to Myself"** button, immediate vs. scheduled dispatch (`scheduled_at`), and Step-Up Auth / Maker-Checker approval for large or SMS-enabled broadcasts.
   - **Campaign Telemetry & Retry Inspector (`/broadcasts/[id]`):** Tracks `total_targeted`, `queued_count`, `sent_count`, `failed_count`, `skipped_by_preference_count`, and `in_app_read_count` with 1-click **"Retry Failed Recipients"**.
7. **System Queues, Notification Logs & Health Desk (`/system`):** Real-time telemetry on background queues (Laravel Horizon / BullMQ), **Outbound Email/SMS/Webhook Dispatch Logs** (`QUEUED`, `SENT`, `FAILED`, `SKIPPED_BY_PREFERENCE`), dead-letter job inspection, and 1-click re-dispatch controls.
8. **Immutable Compliance Audit Trail Desk (`/audit-logs`):** Append-only security log (`AuditLog`) recording `actor_id`, `actor_type` (`USER`, `MERCHANT`, `ADMIN`, `SYSTEM`), `tenant_id`, `action`, `reason`, `entity_type`, `entity_id`, JSONB state diffs (`previous_state`, `new_state`), `ip_address`, `user_agent`, and `created_at`.

---

## 3. Dual Settings Management Suite (16 Modular Views Across All Personas)

### Part A: End-User, Buyer, Merchant & Organization Settings (`/dashboard/settings/*`)
1. **Profile & Identity (`/profile`):** Avatar upload (MIME/magic-byte validated, optimized thumbnails), display name, verified email/phone badges, timezone, locale, and active KYC/KYB Tier status badge (`TIER_0`, `TIER_1`, `TIER_2`) with upgrade wizard trigger.
2. **Security, OAuth Connections & Step-Up Auth (`/security`):** Current-password-verified password rotation; **Connected OAuth Accounts (`Google` [Mandatory], `Apple`, `GitHub`)** showing linked status and connect/disconnect controls; multi-step TOTP 2FA setup (QR code, secret key, 6-digit verification, 8 hashed recovery codes); active device sessions with IP/location and 1-click *"Revoke All Other Sessions"*.
3. **Granular Notification Preferences (`/notifications`):** Interactive matrix crossing channels (`Email`, `In-App Bell`, `SMS/WhatsApp`) with categories (`Security & Auth` [locked/mandatory], `Transactions & Escrow` [email/in-app mandatory], `Support & Disputes`, `Product Updates & Newsletters`, `Weekly Digests`) with optimistic autosave.
4. **Organization & Team RBAC (`/team`):** Team member table (`OWNER`, `ADMIN`, `FINANCE_MANAGER`, `OPERATIONS_MEMBER`, `VIEWER`), signed expiring invitations, seat quota progress bar, and policy-guarded role updates.
5. **Billing, Subscriptions & Tax Receipts (`/billing`):** Active plan, usage quotas, plan upgrade/downgrade modal, saved payment methods, and sequential PDF tax invoice/receipt history.
6. **Developer API Keys & Webhooks (`/api-keys`):** Scoped personal access tokens (`read`, `write`, `payouts`), 1-time secret reveal (requiring Step-Up Auth), outbound webhook URL + HMAC signing secret configuration, and delivery logs.
7. **Merchant Payouts, KYB & Storefront (`/merchant` or `/payouts`):** Verified NUBAN bank accounts (enforcing real-time bank name-enquiry match + Step-Up 2FA to modify), settlement schedule (`Auto` vs. `Manual`), custom storefront/proposal branding, and tax/TIN details.
8. **Account, Privacy & NDPR/GDPR Controls (`/account`):** Cookie/consent preferences, 1-click **Request Account Data Archive** (`POST /api/v1/user/export-data`), and Step-Up verified **Delete Account** (`DELETE /api/v1/user/account`) with 30-day recovery window disclosure.

### Part B: Admin Platform Configuration Engine (`[ADMIN_PATH]/settings/*` & `PlatformSetting`)
Store all dynamic parameters in the `platform_settings` table (`key`, `value` JSONB, `category`, `description`, `is_public`, `updated_by_admin_id`, `updated_at`) cached in Redis and invalidated immediately on update. **Never require editing raw JSON or YAML**—render native toggles, numeric steppers with unit labels, and media dropzones across 8 sub-pages:
1. **General (`/general`):** Brand name, support email, logo/favicon uploaders, default currency/timezone, legal links.
2. **Fees, VAT & Financials (`/fees`):** Commission percentages, fee caps (in subunits), VAT rate (7.5%), default fee bearer, minimum payout thresholds, and auto-release escrow countdown hours (e.g., 72h).
3. **KYC Tier Limits & AML Rules (`/limits`):** Per-transaction and daily volume caps for `TIER_0`, `TIER_1`, and `TIER_2`; AML velocity hold thresholds; API rate limits; max upload sizes.
4. **Features & Flags (`/features`):** Runtime module switches, registration mode (`Open`, `Invite Only`, `Closed`), OAuth provider toggles (`Enable Google OAuth` [on by default], `Enable Apple/GitHub OAuth`), and channel toggles (`Enable SMS`, `Enable WhatsApp`).
5. **Security Policies (`/security`):** Session lifetime, mandatory Admin/Merchant 2FA enforcement, Step-Up Auth timeout window (default 5 mins), and brute-force lockout rules.
6. **Email & SMTP Gateway (`/email-smtp`):** Runtime SMTP host, port, encryption (`TLS`/`SSL`), username/password, sender name/email, global email footer editor, and an interactive **"Send Test Email"** modal that dispatches a live diagnostic email using the saved configuration.
7. **Integrations & OAuth Credentials (`/integrations`):** Active provider selectors (`OAuth 2.0 Providers` [Google Client ID, Client Secret, & Callback URI mandatory], `Payment Gateway`, `SMS/WhatsApp Dispatcher`, `Storage Driver`, `Identity/KYC Verifier`) and encrypted API keys with Step-Up reveal toggles.
8. **Maintenance & Incident Desk (`/maintenance`):** Maintenance mode toggle, custom banner, staff bypass token generator, and **72-Hour Data Breach Notification** broadcast workflow.

---

## 4. Centralized Notification, Email & Filtered Broadcast Dispatch Rules (Strict Enforcement)

Backend code must **never** bypass user preferences or admin settings by calling raw mail/SMS facades directly in controllers. Route all transactional alerts and Admin broadcasts through a unified **`NotificationDispatcherService`**:
1. **Runtime Admin Config Binding:** Always load SMTP credentials, sender identity, email footer, and active SMS/WhatsApp drivers dynamically from cached `PlatformSetting` (falling back to `.env` defaults only when unconfigured) so changes made in `[ADMIN_PATH]/settings/email-smtp` take effect immediately in production.
2. **Strict User Preference Matrix Enforcement:**
   - Before queueing any notification on `email`, `in_app`, or `sms`, check the recipient's `user_notification_preferences` record for that category.
   - **Mandatory Non-Bypassable Alerts:** Security alerts (OTP, Password Reset, 2FA/Step-Up changes, New Device Login), Critical Financial/Legal notices (Escrow Funded, Payout Sent, Dispute Opened/Resolved, Terms Updated), NDPR/GDPR Privacy confirmations, and Admin broadcasts classified as `SYSTEM_ANNOUNCEMENT` **always dispatch** on transactional email and in-app bell regardless of marketing/digest opt-outs.
   - **Optional / Marketing / Newsletter Broadcasts:** Product updates, newsletters (`MARKETING_NEWSLETTER`), tips, and weekly digests must strictly respect user opt-in/opt-out toggles (`SKIPPED_BY_PREFERENCE` if disabled) and include 1-click `List-Unsubscribe` links.
3. **Post-Commit Queueing, Chunked Broadcast Fan-Out & Dispatch Audit Logging:**
   - Dispatch all notifications asynchronously **after database transaction commit** (`ShouldQueueAfterCommit` in Laravel Horizon / post-`$transaction` BullMQ job in NestJS).
   - **Chunked Audience Broadcasts:** Never iterate over large user segments synchronously in an HTTP request; enqueue a coordinator job (`DispatchBroadcastCampaignJob`) that cursor-chunks matched recipients (e.g., 500 per batch) into rate-limited queue jobs linked by `broadcast_campaign_id`.
   - Assign an immutable event occurrence ID (or entity transition version) in the domain transaction. Deduplicate attempts by occurrence, recipient and channel; retries reuse the identity, while later valid occurrences receive new IDs. Use a stable, nonnumeric job ID without `:` when targeting BullMQ, such as `notification-<SHA256(eventOccurrenceId, recipientId, channel)>`.
   - Record every dispatch attempt (`QUEUED`, `SENT`, `FAILED`, `SKIPPED_BY_PREFERENCE`, `error_message`) for observability and 1-click retry in `[ADMIN_PATH]/system` and `[ADMIN_PATH]/broadcasts/[id]`.

---

## 5. Turnkey Support Ticket System & Dispute Escalation (`/dashboard/tickets` & `[ADMIN_PATH]/tickets`)

- **Customer & Merchant Portal (`/dashboard/tickets`):** Paginated ticket table, validated creation modal with category (`BILLING`, `ESCROW_DISPUTE`, `KYC_VERIFICATION`, `TECHNICAL`), priority, attachment uploader, and split-pane conversation thread with SLA countdown and post-resolution CSAT rating.
- **Direct Ticket-to-Dispute Linking:** Tickets tagged to a specific transaction/milestone allow 1-click escalation into the **Admin Dispute Arbitration Desk** with full conversation and attachment context preserved.
- **Admin Triage Console (`[ADMIN_PATH]/tickets`):** Unified queue filtered by status, priority, and SLA proximity (<2h breach warning), 1-click staff assignment, canned responses (`/` shortcut), and **Internal Staff Notes** (`is_internal_note = true`, amber-highlighted and strictly hidden from non-admin API responses).

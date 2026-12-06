# Shared Reference: Multi-Persona System Suites, Closed-Loop Workflows & Notification Fan-Out

> **Context Pointer Target:** Single Source of Truth loaded by [`laravel_agent_md.md`](../../agents/laravel_agent_md.md), [`nestjs_agent_md.md`](../../agents/nestjs_agent_md.md), [`nextjs_agent_md.md`](../../agents/nextjs_agent_md.md), [`product_project_manager_agent_md.md`](../../agents/product_project_manager_agent_md.md), and [`executive_council_agent_md.md`](../../agents/executive_council_agent_md.md).
> **Anti-Fragmentation Mandate:** Never build a half-wired platform where one role (e.g., Merchant or Admin) has views while the counterparty (Buyer, Guest, Team Member, or Compliance Officer) hits dead ends. Every workflow must be implemented as a **complete, closed loop across all participating user types**.

---

## 1. The 5 Complete Persona Suites (Zero Fragmentation)

Depending on the platform domain (fintech, escrow, marketplace, B2B SaaS, event ticketing, booking, or venture studio product), implement complete, role-tailored suites for all applicable personas:

```mermaid
flowchart LR
    M["1. Merchant / Provider / Organizer<br>• Multi-Step Offer/Project/Event Studio<br>• 3-Bucket Sub-Wallet (Avail / Escrow / Reserve)<br>• Tiered KYB/KYC & NUBAN Name-Match Payouts<br>• Deliverable Vault, CRM & Webhooks"] <-->|Signed Magic Link / Contract| G["2. Counterparty / Guest Portal (/p/[token])<br>• Zero-Signup Preview & Itemized Fee Breakdown<br>• Instant Payment / Escrow Deposit<br>• 1-Click Post-Pay 'Claim Account'"]
    G -->|Progressive Account Claim| B["3. Buyer / Client / Attendee<br>• Active Milestones / Orders / Passes Tracker<br>• Deliverable Inspection & 1-Click Release<br>• Revision / Dispute Launchpad & Refund Tracker<br>• Sequential Tax Invoice & Receipt Vault"]
    M <--> T["4. Organization / Team RBAC<br>• Owner / Admin / Finance / Ops / Viewer<br>• Workspace Switcher & Approval Rules"]
    M & B & T <--> A["5. Role-Segregated Admin Portal<br>• Super Admin / Finance / Compliance / Arbitrator / Support<br>• Maker-Checker Dual Approval on Overrides<br>• 8 Operational Desks (incl. Filtered Broadcasts)"]
```

### Persona 1: Merchant / Vendor / Service Provider / Event Organizer Suite
1. **Onboarding & Tiered KYB/KYC Progress Header:**
   - Persistent, non-blocking status bar indicating current verification tier (`TIER_0` Sandbox/Draft $\rightarrow$ `TIER_1` Basic Individual NIN/BVN + Verified Bank $\rightarrow$ `TIER_2` Full Corporate CAC/TIN) with a 1-click multi-step wizard to unlock higher transaction and payout limits.
2. **Core Creation & Fulfillment Studio:**
   - Multi-step creation wizard (>4–5 fields split into logical steps) for projects, milestone proposals, invoices, products, services, or events.
   - Deliverable & Asset Vault: Upload work deliverables, digital goods, or fulfilment proofs to private storage (Cloudflare R2 / S3) with SHA-256 integrity hashes and signed preview links.
   - Shareable Distribution Bar: 1-click copy link, pre-filled WhatsApp share trigger (`wa.me/`), QR code generator, and direct email dispatch to the client/buyer.
3. **3-Bucket Financial Sub-Wallet & Settlement Center:**
   - Never represent a merchant's balance as a single ambiguous integer. Maintain three explicit 64-bit integer subunit balances (`amount_kobo` / `amount_cents`):
     - **`available_balance`:** Cleared funds eligible for immediate withdrawal to a verified bank account.
     - **`locked_escrow_balance`:** Client-funded deposits currently held in escrow awaiting deliverable approval or auto-release countdown completion.
     - **`disputed_or_reserve_balance`:** Funds temporarily frozen due to an active client dispute, chargeback investigation, or rolling settlement reserve.
   - **NUBAN / Bank Account Name-Enquiry Verification:** Adding or updating a payout bank account must query the payment gateway's bank name-enquiry API in real time and verify that the resolved account holder name matches the merchant's verified KYC/KYB legal name (plus require Step-Up 2FA/password confirmation).
4. **Customer CRM, Analytics & Developer Integrations:**
   - Paginated directory of repeat clients/buyers, lifetime volume per client, sequential tax/VAT invoice exports (CSV/PDF), scoped API keys, and HMAC-signed outbound merchant webhooks.

### Persona 2: End-User / Buyer / Client / Customer / Attendee Suite
1. **Unified Action & Timeline Center:**
   - Dashboard displaying active contracts, funded milestones, orders, bookings, or event passes with visual state timelines and live countdown badges (e.g., *"48h remaining to review deliverable before automatic release"*).
2. **Deliverable Inspection & Escrow Decision Console:**
   - Secure viewer to inspect submitted deliverables or fulfilment proofs with three explicit, policy-guarded actions:
     - **Approve & Release Funds** (requires confirmation; immediately credits Merchant `available_balance` and dispatches receipts).
     - **Request Revision** (pauses auto-release timer, logs structured feedback to the activity thread, and notifies Merchant).
     - **Open Formal Dispute** (moves funds from `locked_escrow_balance` to `disputed_or_reserve_balance`, collects evidence attachments, and routes to the Admin Dispute Arbitration Desk).
3. **Payment Methods, Refund Tracker & Sequential Tax Receipt Vault:**
   - Manage saved cards/virtual account references, track pending/approved refunds in real time, and download immutable, sequentially numbered PDF receipts and VAT invoices (`INV-YYYY-XXXXXX`).

### Persona 3: Counterparty / Unauthenticated Guest / Recipient Portal (`/p/[token]` or `/checkout/[ref]`)
- **Zero-Friction External Entry:** When a merchant shares a proposal, invoice, payment link, or event invitation via WhatsApp/Email, the recipient opens a fast, mobile-first public portal (`/p/[token]`) verified by a signed token.
- **Upfront Transparency:** Displays the merchant's verified trust badge, itemized deliverables/line items, exact fee + VAT breakdown, and non-custodial escrow/refund protection terms.
- **No Forced Upfront Registration to Pay:** The counterparty can fund the escrow virtual account, complete card checkout, or claim a ticket with minimal input (Name + Email/Phone).
- **1-Click Post-Transaction "Claim Your Account" Conversion:** Immediately on the payment success screen (and in the receipt email/WhatsApp), present a 1-click **"Set a Password / Sign In with Google to Track & Approve This Milestone"** card that converts the guest into a full **Buyer/Client** account with all prior transactions automatically linked by verified email/phone.

### Persona 4: Tenant / Organization Team Suite (Multi-User Workspaces)
- **Role-Adaptive Workspace Switcher:** Header/sidebar switcher allowing a user to toggle cleanly between **Personal/Buyer Mode**, **Merchant Studio**, and **Team Organization Workspaces** without re-authenticating.
- **5-Tier Organization RBAC Enforced in Backend Policies/Guards:**
  - `OWNER`: Full workspace control, billing, ownership transfer, and workspace deletion.
  - `ADMIN`: Team management, KYB submission, settings, and operational overrides.
  - `FINANCE_MANAGER`: View ledgers, download tax invoices, initiate payouts, and reconcile settlements (cannot alter team roles).
  - `OPERATIONS_MEMBER`: Create/manage projects, milestones, catalog items, and support tickets (cannot withdraw funds or change bank accounts).
  - `VIEWER`: Read-only access to dashboards, analytics, and reports.

### Persona 5: Role-Segregated Admin, Broadcasts & Maker-Checker Suite (`[ADMIN_PATH]/*`)
- Never treat all staff in the `admins` table as unrestricted superusers. Enforce **5 Admin RBAC Roles** across the **8 Operational Admin Desks**—including the **Broadcasts, Targeted Notifications & Newsletter Studio (`/broadcasts`)** with dynamic audience filter segments (see [`admin-settings-and-tickets.md`](./admin-settings-and-tickets.md)):
  - `SUPER_ADMIN`: Full system configuration, admin staff provisioning, maintenance mode, broadcast campaign dispatch, and Maker-Checker final sign-off.
  - `FINANCE_TREASURY_ADMIN`: Ledger inspection, gateway reconciliation, disbursement retries, and fee configuration proposals.
  - `COMPLIANCE_KYC_OFFICER`: KYC/KYB document review queue, AML velocity alert triage, compliance broadcasts, and account freeze/unfreeze actions.
  - `DISPUTE_ARBITRATOR`: Milestone/order dispute evidence inspection and escrow split/refund/release execution.
  - `SUPPORT_AGENT`: Customer support ticket triage, internal notes, draft broadcast creation, and read-only user inspection.

---

## 2. Closed-Loop Domain State Machine Mandate

Never mutate status columns using ad-hoc string assignments (`$model->status = 'DONE'`). Enforce an explicit **State Machine** where every transition validates preconditions, executes inside an atomic database transaction, mutates the 3-bucket double-entry ledger, writes an `AuditLog` diff, and triggers post-commit multi-party notifications:

| Transition | Actor | Preconditions & Guards | Ledger Mutation (Atomic) | Multi-Party Notification Fan-Out |
| :--- | :--- | :--- | :--- | :--- |
| `DRAFT` $\rightarrow$ `PUBLISHED` | Merchant / Ops | Validated line items, amounts $> 0$, KYC tier limit check | None (Intent created) | **Counterparty:** Magic link via Email/WhatsApp.<br>**Merchant:** Shareable link ready toast. |
| `PUBLISHED` $\rightarrow$ `FUNDED_ESCROW` | Buyer / Guest / Webhook | Verified HMAC webhook + unique `payment_reference` | Debit `GatewayClearing`, Credit Merchant `locked_escrow_balance` | **Buyer:** Sequential PDF Receipt + Claim Account link.<br>**Merchant:** *"Funds locked in escrow—start work"* (Email + In-App + SMS/WA). |
| `FUNDED_ESCROW` $\rightarrow$ `IN_REVIEW` | Merchant | Deliverable uploaded + SHA-256 hash recorded | Remains in `locked_escrow_balance`; starts auto-release timer | **Buyer:** *"Deliverable submitted—review within [X] hours"* (Email + In-App + SMS/WA). |
| `IN_REVIEW` $\rightarrow$ `COMPLETED` | Buyer (or Auto-Release Cron) | Buyer 1-click approval OR grace timer expired with 0 disputes | Debit `locked_escrow_balance`, Credit `PlatformFee` + `VatPayable` + Merchant `available_balance` | **Merchant:** *"Milestone released to Available Balance"*.<br>**Buyer:** Final completion receipt & rating prompt. |
| `FUNDED/REVIEW` $\rightarrow$ `DISPUTED` | Buyer or Merchant | Reason + evidence submitted prior to release | Debit `locked_escrow_balance`, Credit `disputed_or_reserve_balance` | **Both Parties:** Dispute opened + evidence deadline.<br>**Admin Arbitrator:** High-priority Dispute Desk alert. |
| `DISPUTED` $\rightarrow$ `RESOLVED_*` | Admin Arbitrator | Step-Up Auth + mandatory arbitration note | Split/transfer `disputed_or_reserve_balance` to Buyer refund and/or Merchant `available_balance` | **Buyer & Merchant:** Formal arbitration ruling + settlement summary. |
| `AVAILABLE` $\rightarrow$ `PAYOUT_SENT` | Merchant / Finance | Step-Up Auth + KYC Tier limit + NUBAN Name-Match verified | Debit `available_balance`, Credit `PayoutClearing` (reversed only via verified failure webhook) | **Merchant:** Payout dispatched / bank credit confirmation (Email + In-App + SMS). |

# Deep Systems Reference: Stateless Auth, API Documentation & Security Invariants

This guide establishes the non-negotiable systems engineering standards for implementing stateless authentication tokens, authoring production-grade API documentation before frontend development begins, and defending backend APIs against critical vulnerabilities (BOLA/IDOR, SSRF, SQL Injection, Webhook forgery).

---

## 1. Stateless Authentication & Token Architecture (Sanctum / JWT / PASETO)

### A. The Stateless API Mandate

Classify login/signup, OAuth callbacks, signed guest resources and provider webhooks separately and verify their credentials, state/PKCE, signed capability or raw-payload signature as appropriate. Follow the shared route trust-boundary policy; customer Bearer tokens are not required for provider webhooks.
Modern distributed backends must serve diverse clients (web Single Page Applications, mobile apps, third-party integrations, microservices) without sticky server sessions.
- **Strict Rule:** Protected REST API routes (`/api/*`) MUST authenticate via stateless Bearer tokens:
  ```http
  Authorization: Bearer <token_string>
  ```
- **Prohibition:** Upstream Bearer APIs must not depend on browser session cookies or framework session middleware. Browser-facing BFF session routes follow the shared authorization/CSRF policy and forward credentials server-side. Token lookup/revocation state may live in the configured database or cache; Bearer transport does not imply storage-free validation.

### B. Cryptographic Token Implementations
1. **Laravel Sanctum Personal Access Tokens:**
   - Client exchanges credentials for a high-entropy plain-text token.
   - The token hash is stored in PostgreSQL (`personal_access_tokens` table) with abilities/scopes and expiration timestamp.
   - Validated statelessly per request via `auth:sanctum` guard.
2. **Stateless JSON Web Tokens (JWT - RFC 7519):**
   - Cryptographically signed JSON payloads.
   - **Recommended Signature:** Asymmetric RS256 / EdDSA (Private key on auth server, public key on verification services) or symmetric HS256 with $\ge 256$-bit random secrets.
   - **Standard Claims Checklist:**
     - `sub` (Subject): The internal User UUID.
     - `iss` (Issuer): The authoritative auth domain (e.g., `https://auth.example.com`).
     - `aud` (Audience): The target API resource (e.g., `https://api.example.com`).
     - `exp` (Expiration Time): Unix timestamp ($\le 15\text{--}60$ minutes for access tokens).
     - `iat` (Issued At): Unix timestamp.
     - `jti` (JWT ID): Unique UUID per token instance (enables instant revocation).
     - `tenant_id`: Active tenant/organization identifier.
3. **PASETO (Platform-Agnostic Security Tokens):**
   - Secure alternative to JWT that eliminates algorithm confusion vulnerabilities (e.g., `alg: none` exploits).
   - Use `v4.public` (asymmetric Ed25519) for public claims or `v4.local` (symmetric XChaCha20-Poly1305) for encrypted payload tokens.

### C. Token Rotation & Instant Revocation
```
[Client]                      [Auth Server]                  [Redis Cache]
   │                                │                              │
   ├── Request with Access Token ───┼──────────────────────────────┤
   │   (Expires in 15 min)          │                              │
   │                                │                              │
   ├── Access Token Expired (401) ──┤                              │
   │                                │                              │
   ├── POST /api/v1/auth/refresh ───┤                              │
   │   (Sends Refresh Token)        │                              │
   │                                ├── Validate & Invalidate ─────┼──> Blacklist Old Refresh Token
   │                                │   Old Refresh Token          │
   │                                ├── Issue New Access & ────────┼──> Store New Token Epoch
   │                                │   New Refresh Token          │
   │                                │                              │
   │<── Return Token Pair ──────────┤                              │
```
- **Instant Revocation via Redis Blocklist:** When a user logs out, changes passwords, or is suspended, publish their `jti` or user `token_version` to Redis with a TTL equal to the remaining token lifetime:
  ```redis
  SET blocklist:jti:<jti_uuid> 1 EX 900
  ```
- Fast token validation middleware performs an $O(1)$ memory check against Redis before processing the request.

---

## 2. API Documentation First Protocol

### A. The Contract Handshake
Backend engineers MUST NOT write application code in isolation. The API contract is the binding interface between systems.
1. **Sequence:**
   - **Step 1:** Backend authors OpenAPI specification (`docs/openapi.yaml`).
   - **Step 2:** Backend exports interactive documentation (`docs/API_DOCUMENTATION.md` and Swagger/Postman).
   - **Step 3:** Frontend confirms reachability and data contract suitability.
   - **Step 4:** Frontend and Backend implement against the frozen contract.

### B. Standard Response Envelopes

#### 1. Success Envelope (200 OK / 201 Created):
```json
{
  "success": true,
  "data": {
    "id": "ord_01HXYZ7890ABC",
    "status": "PAID",
    "amount_cents": "250000",
    "currency": "USD",
    "created_at": "2026-10-24T12:00:00Z"
  },
  "message": "Order successfully funded",
  "meta": {
    "version": "1.0",
    "request_id": "req_01HXYZ1234"
  }
}
```

#### 2. Paginated Success Envelope:
```json
{
  "success": true,
  "data": [ ... ],
  "message": "Transactions retrieved",
  "meta": {
    "current_page": 1,
    "per_page": 25,
    "total_records": 104,
    "total_pages": 5,
    "has_next_page": true
  }
}
```

#### 3. Structured Error Envelope (400 / 401 / 403 / 404 / 409 / 422 / 500):
```json
{
  "success": false,
  "error": {
    "code": "INSUFFICIENT_FUNDS",
    "message": "The available wallet balance is insufficient to complete this transfer.",
    "details": {
      "requested_amount_cents": "500000",
      "available_balance_cents": "125000"
    }
  },
  "meta": {
    "request_id": "req_01HXYZ1234"
  }
}
```

---

## 3. Core API Security Invariants

### A. Broken Object Level Authorization (BOLA / IDOR) Defense
BOLA is the #1 vulnerability on the OWASP API Security Top 10. It occurs when an endpoint accepts a resource ID from a user without verifying that the requesting user owns or has rights to that resource.

#### Vulnerable Pattern (Direct Model Lookup):
```python
# VULNERABLE: Any authenticated user can view any invoice by guessing its ID:
@router.get("/invoices/{invoice_id}")
def get_invoice(invoice_id: str, current_user: User = Depends(get_current_user)):
    return db.query(Invoice).filter(Invoice.id == invoice_id).first()
```

#### Hardened Pattern (Tenant & Ownership Scoping):
```python
# HARDENED: Query is strictly scoped to the user's organization:
@router.get("/invoices/{invoice_id}")
def get_invoice(invoice_id: str, current_user: User = Depends(get_current_user)):
    invoice = db.query(Invoice).filter(
        Invoice.id == invoice_id,
        Invoice.organization_id == current_user.organization_id
    ).first()

    if not invoice:
        # Return 404 rather than 403 to prevent object existence enumeration
        raise HTTPException(status_code=404, detail="Invoice not found")

    return invoice
```

### B. SQL Injection Defense: Prepared Statements Exclusively
Never construct database queries using string interpolation, string formatting (`f"..."`), or raw concatenation:
```sql
-- VULNERABLE:
SELECT * FROM users WHERE email = '` + req.body.email + `';

-- HARDENED (Parameterized Query):
SELECT * FROM users WHERE email = $1;
```
ORM query builders and parameterized drivers automatically bind variables outside the SQL AST, neutralizing injection vectors.

### C. Server-Side Request Forgery (SSRF) Defense
When accepting a URL from a client (e.g., webhook configuration, avatar import, URL unfurlers):
1. **Private IP & Loopback Blocklist:** Strictly block requests to internal ranges:
   - `127.0.0.0/8` (Loopback)
   - `10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16` (RFC 1918 Private networks)
   - `169.254.169.254` (Cloud Instance Metadata Service - AWS, GCP, Azure)
   - `::1`, `fc00::/7`, `fe80::/10` (IPv6 Loopback and Link-local)
2. **DNS Resolution Check:** Resolve the hostname to an IP address BEFORE making the HTTP request, and verify the resolved IP against the blocklist to prevent DNS rebinding attacks.
3. **Disable Redirects:** Prevent the client from following HTTP 301/302 redirects to internal endpoints.

### D. Webhook Cryptographic Verification (HMAC SHA-256)
Incoming webhooks from third parties (Stripe, Paystack, Monnify, GitHub) must be cryptographically verified:
1. **Raw Body Requirement:** Calculate the HMAC against the **raw, unparsed HTTP request body**. Do not parse JSON before signature calculation; key reordering or whitespace changes will invalidate the signature.
2. **Constant-Time Comparison:** Compare the calculated signature against the header using constant-time algorithms (`hash_equals()` in PHP, `crypto.timingSafeEqual()` in Node.js, `hmac.compare_digest()` in Python) to prevent timing side-channel attacks.

### E. File Upload Hygiene
When handling user file uploads:
1. **Magic-Byte MIME Verification:** Never trust the client-supplied `Content-Type` header or file extension. Inspect the file's binary magic bytes using `libmagic` / `file-type` to detect the authentic MIME type.
2. **Random UUID Renaming:** Discard the original filename. Store the file using a secure random UUID: `${uuidv4()}.${validated_extension}`.
3. **Private Cloud Storage:** Store uploads in private S3/GCS buckets with public access blocked. Deliver files to authorized users via short-lived Presigned URLs ($\le 5\text{--}15$ minutes expiration).

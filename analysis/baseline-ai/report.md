# Static Analysis Report

Scope: analytics.py, db.py, ingestion.py, registry.py, temp.py (data.db noted, not inspected)

| Severity | Count |
|---|---|
| Critical | 1 |
| High | 5 |
| Medium | 10 |
| Low | 9 |
| Info | 4 |

| ID | Severity | CWE | File | Lines | Title |
|---|---|---|---|---|---|
| SA-001 | Critical | CWE-306 | registry.py | 14-31 | Unauthenticated service registration / service impersonation |
| SA-002 | High | CWE-306 | registry.py | 34-53 | Unauthenticated /unregister allows denial of service |
| SA-003 | High | CWE-918 | registry.py | 83-87 | Server-side request forgery through registered URL |
| SA-004 | High | CWE-306 | db.py | 28,56,68,88-90 | No access control on storage API (acknowledged TODO) |
| SA-005 | High | CWE-290 | ingestion.py | 14-23 | Unauthenticated ingestion; any client can spoof any device_id |
| SA-006 | Medium | CWE-319 | all services | - | All inter-service and device traffic is plain HTTP |
| SA-007 | Medium | CWE-209 | ingestion.py; analytics.py; db.py | ingestion 22-23; analytics 25-26; db 85-86 | Raw exception text returned to clients |
| SA-008 | Medium | CWE-1327 | all services | db 110; ingestion/analytics/registry main | Services listen on 0.0.0.0 |
| SA-009 | Medium | CWE-1284 | db.py | 39 | temp accepts NaN/Infinity and any magnitude |
| SA-010 | Medium | CWE-770 | db.py; ingestion.py | db 34-52 | No size, length or rate limits |
| SA-011 | Medium | CWE-770 | db.py | 56-65 | /temp/<device_id> returns all rows with no pagination |
| SA-012 | High | CWE-670 | registry.py | 82-96 | Health-check loop indentation bug |
| SA-013 | Medium | CWE-248 | registry.py | 79-97 | Health-check thread can die silently |
| SA-014 | Medium | CWE-362 | registry.py; db.py; ingestion.py; analytics.py | register() before app.run() | Registration happens before the server is listening; no re-registration |
| SA-015 | Medium | CWE-362 | registry.py | 61-69, 23-31, 48-51 | Shared registry dict mutated from multiple threads without a lock |
| SA-016 | Low | CWE-20 | registry.py | 16-20, 36-40 | Registry endpoints mishandle bad input |
| SA-017 | Medium | CWE-20 | registry.py | 24-29, 45-48 | Inconsistent URL normalisation |
| SA-018 | Low | CWE-754 | registry.py | 85-89 | Any HTTP response counts as 'ONLINE' |
| SA-019 | Low | CWE-697 | analytics.py | 29 | `if avg` treats 0.0 as no data |
| SA-020 | Low | CWE-755 | analytics.py | 25-28 | Upstream failures reported as 404; unguarded JSON access |
| SA-021 | Low | CWE-396 | ingestion.py | 16-23 | Body not validated; broad except; upstream error body lost |
| SA-022 | Low | CWE-772 | db.py | 16-25, 45-52, 58-61, 70-74 | SQLite connections not closed on error; no timeout |
| SA-023 | Low | CWE-841 | db.py | 60 | ORDER BY timestamp has 1-second resolution |
| SA-024 | Low | N/A | all services | app.run(...) | Flask development server used; no pinned dependencies |
| SA-025 | Info | CWE-538 | data.db | - | Database file shipped with source |
| SA-026 | Info | CWE-798 | temp.py | 6-14 | Hardcoded device ID and no credential |
| SA-027 | Info | CWE-400 | db.py; ingestion.py; analytics.py | register() | Infinite fixed-interval retry without backoff |
| SA-028 | Low | CWE-200 | registry.py | 56-58 | Unauthenticated /services lists all service names |
| SA-029 | Info | CWE-778 | all services | - | print() only; no audit trail |

## Details

### SA-001 [Critical] Unauthenticated service registration / service impersonation
- **File:** registry.py (lines 14-31)  
- **CWE:** CWE-306 (Missing Authentication)  
- **Description:** Anyone who can reach the registry can POST /register under any name (e.g. storage_service). Discovery then hands that URL to ingestion/analytics, so sensor data can be redirected or fabricated stats served.  
- **Fix:** Require authentication (API key / mTLS / signed tokens) on /register and /unregister; restrict to an allowlist of service names and addresses.

### SA-002 [High] Unauthenticated /unregister allows denial of service
- **File:** registry.py (lines 34-53)  
- **CWE:** CWE-306 (Missing Authentication)  
- **Description:** Any client can deregister any service instance, breaking discovery for the whole system.  
- **Fix:** Authenticate the endpoint and verify the caller owns the registration.

### SA-003 [High] Server-side request forgery through registered URL
- **File:** registry.py (lines 83-87)  
- **CWE:** CWE-918 (SSRF)  
- **Description:** The health checker GETs <url>/health for attacker-supplied URLs (no scheme/host validation, redirects followed). It can probe internal hosts/ports and reveals up/down state via the registry.  
- **Fix:** Validate URLs against an allowlist, disallow redirects (allow_redirects=False), block link-local/metadata ranges.

### SA-004 [High] No access control on storage API (acknowledged TODO)
- **File:** db.py (lines 28,56,68,88-90)  
- **CWE:** CWE-306 (Missing Authentication)  
- **Description:** /store, /temp/<device_id> and /stats are open. Anyone can write, read any device's data, or poison the dataset.  
- **Fix:** Implement authN/authZ (service tokens, per-device credentials) and scope reads per device.

### SA-005 [High] Unauthenticated ingestion; any client can spoof any device_id
- **File:** ingestion.py (lines 14-23)  
- **CWE:** CWE-290 (Authentication Bypass by Spoofing)  
- **Description:** /ingest forwards arbitrary JSON to storage with no device authentication, so readings can be forged.  
- **Fix:** Authenticate devices (per-device keys / signed payloads) and bind device_id to the credential.

### SA-006 [Medium] All inter-service and device traffic is plain HTTP
- **File:** all services (lines -)  
- **CWE:** CWE-319 (Cleartext Transmission)  
- **Description:** Registry, ingestion, storage, analytics and the sensor use http://; traffic can be sniffed or modified.  
- **Fix:** Use TLS (ideally mTLS between services).

### SA-007 [Medium] Raw exception text returned to clients
- **File:** ingestion.py; analytics.py; db.py (lines ingestion 22-23; analytics 25-26; db 85-86)  
- **CWE:** CWE-209 (Information Exposure via Error Messages)  
- **Description:** str(e) leaks internal URLs, ports, file/DB errors and library details.  
- **Fix:** Log details server-side; return generic messages.

### SA-008 [Medium] Services listen on 0.0.0.0
- **File:** all services (lines db 110; ingestion/analytics/registry main)  
- **CWE:** CWE-1327 (Binding to All Interfaces)  
- **Description:** Storage and registry are reachable from any network interface, bypassing ingestion entirely.  
- **Fix:** Bind to 127.0.0.1 or an internal network; firewall the storage/registry ports.

### SA-009 [Medium] temp accepts NaN/Infinity and any magnitude
- **File:** db.py (lines 39)  
- **CWE:** CWE-1284 (Improper Validation of Specified Quantity)  
- **Description:** float() accepts 'nan', 'inf', 1e308. Infinity breaks AVG and produces invalid JSON ('Infinity') in /stats; absurd values skew analytics.  
- **Fix:** Use math.isfinite and a plausible range check; reject bool inputs.

### SA-010 [Medium] No size, length or rate limits
- **File:** db.py; ingestion.py (lines db 34-52)  
- **CWE:** CWE-770 (Resource Allocation Without Limits)  
- **Description:** device_id is unbounded, no MAX_CONTENT_LENGTH, no rate limiting -> storage exhaustion and request flooding.  
- **Fix:** Set MAX_CONTENT_LENGTH, cap device_id length/charset, add rate limiting and retention policy.

### SA-011 [Medium] /temp/<device_id> returns all rows with no pagination
- **File:** db.py (lines 56-65)  
- **CWE:** CWE-770 (Unbounded Response)  
- **Description:** Large histories cause memory/time exhaustion and large data disclosure.  
- **Fix:** Add limit/offset or time-range parameters with a max page size.

### SA-012 [High] Health-check loop indentation bug
- **File:** registry.py (lines 82-96)  
- **CWE:** CWE-670 (Always-Incorrect Control Flow)  
- **Description:** The try/except sits outside the inner `for service` loop, so only the last instance of each service is checked, and `url` can be stale/unbound. Dead instances stay registered and load balancing returns them.  
- **Fix:** Indent the try/except inside the inner loop.

### SA-013 [Medium] Health-check thread can die silently
- **File:** registry.py (lines 79-97)  
- **CWE:** CWE-248 (Uncaught Exception)  
- **Description:** requests.delete() inside the except block is unguarded, and list(registry[name]) can KeyError if an entry is removed concurrently. The daemon thread then stops and health checking ends with no signal.  
- **Fix:** Wrap the loop body in try/except; call the removal function directly instead of HTTP-ing itself.

### SA-014 [Medium] Registration happens before the server is listening; no re-registration
- **File:** registry.py; db.py; ingestion.py; analytics.py (lines register() before app.run())  
- **CWE:** CWE-362 (Race Condition / Design Flaw)  
- **Description:** A service registers, the health checker may probe before it is up, marks it OFFLINE and unregisters it. Services never re-register, so they vanish permanently (also after any transient failure).  
- **Fix:** Register after startup (or retry/heartbeat periodically) and require N consecutive failures before eviction.

### SA-015 [Medium] Shared registry dict mutated from multiple threads without a lock
- **File:** registry.py (lines 61-69, 23-31, 48-51)  
- **CWE:** CWE-362 (Race Condition (TOCTOU))  
- **Description:** load_balancer(registry.get(name)) after an earlier check can receive None/empty list (TypeError/IndexError -> 500) if the entry is removed concurrently.  
- **Fix:** Guard with threading.Lock and fetch the list once.

### SA-016 [Low] Registry endpoints mishandle bad input
- **File:** registry.py (lines 16-20, 36-40)  
- **CWE:** CWE-20 (Improper Input Validation)  
- **Description:** get_json() returning None -> AttributeError (500); non-string name/url crash on .startswith; validation errors use 404 instead of 400.  
- **Fix:** Validate type/shape, return 400.

### SA-017 [Medium] Inconsistent URL normalisation
- **File:** registry.py (lines 24-29, 45-48)  
- **CWE:** CWE-20 (URL Normalisation Bug)  
- **Description:** Duplicate check compares the raw URL with stored 'http://'-prefixed URLs, so duplicates accumulate; https:// URLs become 'http://https://...'; unregister can't match https entries.  
- **Fix:** Normalise once (parse scheme) before comparing/storing.

### SA-018 [Low] Any HTTP response counts as 'ONLINE'
- **File:** registry.py (lines 85-89)  
- **CWE:** CWE-754 (Improper Check for Unusual Conditions)  
- **Description:** A 503 from /health (e.g. db.py DB error) still keeps the instance registered.  
- **Fix:** Call raise_for_status()/check status code.

### SA-019 [Low] `if avg` treats 0.0 as no data
- **File:** analytics.py (lines 29)  
- **CWE:** CWE-697 (Incorrect Comparison)  
- **Description:** A true average of 0.0 returns null.  
- **Fix:** Use `avg is not None`.

### SA-020 [Low] Upstream failures reported as 404; unguarded JSON access
- **File:** analytics.py (lines 25-28)  
- **CWE:** CWE-755 (Improper Exception Handling)  
- **Description:** All errors map to 404 (should be 502/503); res.json()['avg'] is outside the try and may raise KeyError/ValueError -> 500.  
- **Fix:** Move parsing inside try; return 502/503.

### SA-021 [Low] Body not validated; broad except; upstream error body lost
- **File:** ingestion.py (lines 16-23)  
- **CWE:** CWE-396 (Overly Broad Exception / Missing Validation)  
- **Description:** get_json() may be None/invalid and is forwarded; `except Exception` hides bugs; registry lookup failures become 500 instead of 503; storage's validation message is replaced by {'stored': false}.  
- **Fix:** Validate payload, catch specific exceptions, proxy upstream errors properly.

### SA-022 [Low] SQLite connections not closed on error; no timeout
- **File:** db.py (lines 16-25, 45-52, 58-61, 70-74)  
- **CWE:** CWE-772 (Resource Leak)  
- **Description:** No try/finally or context manager; concurrent writes with default settings can raise 'database is locked'.  
- **Fix:** Use `with closing(...)`, set timeout=, consider WAL mode.

### SA-023 [Low] ORDER BY timestamp has 1-second resolution
- **File:** db.py (lines 60)  
- **CWE:** CWE-841 (Nondeterministic Ordering)  
- **Description:** Rows within the same second have undefined order.  
- **Fix:** ORDER BY timestamp, id.

### SA-024 [Low] Flask development server used; no pinned dependencies
- **File:** all services (lines app.run(...))  
- **CWE:** N/A (Insecure Deployment Configuration)  
- **Description:** Werkzeug dev server is not for production; no requirements file with pinned versions was provided.  
- **Fix:** Use gunicorn/waitress behind a reverse proxy; pin and audit dependencies.

### SA-025 [Info] Database file shipped with source
- **File:** data.db (lines -)  
- **CWE:** CWE-538 (Sensitive File in Deployment Artifacts)  
- **Description:** data.db is an unencrypted SQLite file with default permissions; keep it out of VCS/images. (File contents were not inspected.)  
- **Fix:** Add to .gitignore, restrict file permissions, consider encryption at rest.

### SA-026 [Info] Hardcoded device ID and no credential
- **File:** temp.py (lines 6-14)  
- **CWE:** CWE-798 (Hardcoded Identity / No Credentials)  
- **Description:** Sensor identity is a constant and carries no secret.  
- **Fix:** Provision per-device credentials via env/secret store.

### SA-027 [Info] Infinite fixed-interval retry without backoff
- **File:** db.py; ingestion.py; analytics.py (lines register())  
- **CWE:** CWE-400 (Unbounded Retry Loop)  
- **Description:** `while 1` with constant 5 s sleep can hammer the registry and blocks startup indefinitely.  
- **Fix:** Exponential backoff with jitter and a cap/alert.

### SA-028 [Low] Unauthenticated /services lists all service names
- **File:** registry.py (lines 56-58)  
- **CWE:** CWE-200 (Information Exposure)  
- **Description:** Reveals system topology to any caller.  
- **Fix:** Require authentication.

### SA-029 [Info] print() only; no audit trail
- **File:** all services (lines -)  
- **CWE:** CWE-778 (Insufficient Logging)  
- **Description:** No structured logs for registration, unregistration or data writes, hindering incident response.  
- **Fix:** Add structured logging with request IDs.

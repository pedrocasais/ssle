# Static Analysis Report

Scope: `analytics.py`, `db.py`, `ingestion.py`, `registry.py`, `temp.py`, `data.db` (not inspected). Line numbers refer to the files as provided.

## Summary

| Severity | Count |
|---|---|
| Critical | 3 |
| High | 4 |
| Medium | 9 |
| Low | 10 |
| Info | 2 |
| **Total** | **28** |

## Overview

| ID | Severity | CWE | File | Lines | Title |
|---|---|---|---|---|---|
| SEC-001 | Critical | CWE-89 | db.py | 69-70 | SQL injection in /temp/<device_id> |
| SEC-002 | Critical | CWE-78 | registry.py | 100-105 | OS command injection in /ping |
| SEC-003 | Critical | CWE-22 | db.py | 97-101 | Path traversal / arbitrary file read in /export |
| SEC-004 | High | CWE-306 | db.py | 88-94 | Unauthenticated destructive endpoint /admin/purge |
| SEC-005 | High | CWE-798 | db.py | 15 | Hard-coded API key in source |
| SEC-006 | High | CWE-306 | db.py | 18-19, 35-85, 97-101, 114-116 | Authentication defined but never enforced on any endpoint |
| SEC-007 | High | CWE-306 / CWE-345 | registry.py | 15-54 | Unauthenticated service registration enables service hijacking |
| BUG-001 | Medium | CWE-691 | registry.py | 81-96 | Health check loop has wrong indentation (only last instance checked) |
| BUG-002 | Medium | CWE-248 | registry.py | 91-96 | Health-check thread can die on an unhandled exception |
| SEC-008 | Medium | CWE-918 | registry.py | 79-96 | Blind SSRF through registry health checks |
| SEC-009 | Medium | CWE-345 | ingestion.py; analytics.py | ingestion 18-20; analytics 22-23 | Registry responses trusted blindly for downstream calls |
| SEC-010 | Medium | CWE-306 / CWE-20 | ingestion.py | 14-23 | Unauthenticated /ingest with no input validation or rate limiting |
| SEC-011 | Medium | CWE-668 | db.py; registry.py; ingestion.py; analytics.py | db 136; registry 112; ingestion ~48; analytics ~50 | Services bind to 0.0.0.0 |
| SEC-012 | Medium | CWE-319 | all files | - | Plaintext HTTP between all components |
| SEC-013 | Medium | CWE-209 | db.py; ingestion.py; analytics.py | db 112; ingestion 23; analytics 26 | Internal error details returned to clients |
| SEC-014 | Medium | CWE-20 | db.py | 41-50 | Weak input validation in /store |
| BUG-003 | Low | CWE-20 | registry.py | 27-30, 46-47 | URL normalisation only handles http:// |
| BUG-004 | Low | CWE-253 | analytics.py | 29 | Average of 0.0 reported as null |
| BUG-005 | Low | CWE-393 | analytics.py; registry.py | analytics 26; registry 21, 41 | Incorrect HTTP status codes |
| BUG-006 | Low | CWE-400 | all services | ingestion 26-38; db 119-128; analytics register() | Registration only at start-up, unbounded retry, no re-registration |
| SEC-015 | Low | CWE-770 | db.py | 63-75 | Unbounded result set and no rate limiting |
| SEC-016 | Low | CWE-362 | registry.py | 12, 62-70, 79-97 | Shared registry dict mutated by multiple threads without locking |
| SEC-017 | Low | CWE-489 / CWE-1188 | all services | db 136; registry 112; ingestion ~48; analytics ~50 | Flask development server used as the runtime |
| SEC-018 | Low | CWE-208 | db.py | 19 | Non-constant-time API key comparison |
| SEC-019 | Low | CWE-404 | db.py | 23-32, 52-59, 65-71, 80-84, 90-93 | SQLite connections not closed on error paths |
| SEC-020 | Low | CWE-20 | registry.py; ingestion.py | registry 17, 37; ingestion 16 | Missing handling of non-JSON / null request bodies |
| BUG-007 | Info | CWE-561 | db.py | 66-67, 114-116, 130 | Dead / commented-out code and unfinished TODOs |
| SEC-021 | Info | CWE-538 | data.db | - | Database file shipped alongside source |

## Details

### SEC-001 — SQL injection in /temp/<device_id>
- **Severity:** Critical  
- **Category:** security  
- **CWE:** CWE-89  
- **OWASP:** A03:2021 Injection  
- **Location:** `db.py` lines 69-70

**Description:** device_id from the URL is interpolated into the SQL string with an f-string. A request such as /temp/x' OR '1'='1 or a UNION payload dumps or manipulates the DB. The safe parameterised query is left commented out on lines 66-67.

**Recommendation:** Use the parameterised query: conn.execute('SELECT ... WHERE device_id = ? ORDER BY timestamp', (device_id,)). Delete the f-string version.

### SEC-002 — OS command injection in /ping
- **Severity:** Critical  
- **Category:** security  
- **CWE:** CWE-78  
- **OWASP:** A03:2021 Injection  
- **Location:** `registry.py` lines 100-105

**Description:** The 'host' query parameter is placed into a shell command run with shell=True. /ping?host=127.0.0.1;id gives unauthenticated remote code execution on the registry host. The endpoint is also unauthenticated and the server binds 0.0.0.0.

**Recommendation:** Remove the endpoint (it is not used by any service). If needed: subprocess.run(['ping','-c','1',host]) with shell=False, validate host via ipaddress/hostname regex, and require authentication.

### SEC-003 — Path traversal / arbitrary file read in /export
- **Severity:** Critical  
- **Category:** security  
- **CWE:** CWE-22  
- **OWASP:** A01:2021 Broken Access Control  
- **Location:** `db.py` lines 97-101

**Description:** The 'file' parameter is passed to os.path.join('exports', name) with no validation. '../db.py', '../../etc/passwd' or an absolute path (os.path.join discards the prefix) reads any file the process can access, including source code and the API key.

**Recommendation:** Remove the endpoint or resolve the path and verify it stays inside the exports dir (os.path.realpath + commonpath), or use flask.send_from_directory. Add authentication.

### SEC-004 — Unauthenticated destructive endpoint /admin/purge
- **Severity:** High  
- **Category:** security  
- **CWE:** CWE-306  
- **OWASP:** A01:2021 Broken Access Control  
- **Location:** `db.py` lines 88-94

**Description:** Any network client can call DELETE /admin/purge and wipe the entire temperatures table. No auth, no confirmation, no audit log.

**Recommendation:** Require strong authentication/authorisation (admin role), restrict to an internal network, log the action, or remove it.

### SEC-005 — Hard-coded API key in source
- **Severity:** High  
- **Category:** security  
- **CWE:** CWE-798  
- **OWASP:** A07:2021 Identification and Authentication Failures  
- **Location:** `db.py` lines 15

**Description:** API_KEY = '123456789' is committed in source. Anyone with repo access holds the credential; it cannot be rotated without a code change.

**Recommendation:** Load from an environment variable or secrets manager, rotate the exposed key, and scan git history for it.

### SEC-006 — Authentication defined but never enforced on any endpoint
- **Severity:** High  
- **Category:** security  
- **CWE:** CWE-306  
- **OWASP:** A07:2021 Identification and Authentication Failures  
- **Location:** `db.py` lines 18-19, 35-85, 97-101, 114-116

**Description:** check_key() exists but is never called. /store, /temp/<id>, /stats, /export and /admin/purge are all open. The 'TODO: Access Control' comment confirms this is unfinished. Anyone can write fake readings or read all data.

**Recommendation:** Apply check_key via a before_request hook or decorator (return 401 on failure), with a per-service credential. Note ingestion.py/analytics.py do not send X-API-Key and will need updating.

### SEC-007 — Unauthenticated service registration enables service hijacking
- **Severity:** High  
- **Category:** security  
- **CWE:** CWE-306 / CWE-345  
- **OWASP:** A01:2021 Broken Access Control  
- **Location:** `registry.py` lines 15-54

**Description:** Anyone can POST /register with name 'storage_service' and an attacker URL. ingestion.py and analytics.py will then discover and send sensor data to / trust responses from the rogue service (random load-balancing makes it intermittent). /unregister can likewise remove legitimate services (denial of service).

**Recommendation:** Authenticate registrations (shared secret/mTLS/signed tokens), restrict register/unregister to trusted networks, and validate URL format and host allow-list.

### BUG-001 — Health check loop has wrong indentation (only last instance checked)
- **Severity:** Medium  
- **Category:** quality  
- **CWE:** CWE-691  
- **OWASP:** -  
- **Location:** `registry.py` lines 81-96

**Description:** The try/except block is outside the inner 'for service' loop, so for each service name only the final url is health-checked; other instances are never checked or removed.

**Recommendation:** Indent the try/except inside the 'for service' loop.

### BUG-002 — Health-check thread can die on an unhandled exception
- **Severity:** Medium  
- **Category:** quality  
- **CWE:** CWE-248  
- **OWASP:** -  
- **Location:** `registry.py` lines 91-96

**Description:** requests.delete(...) to its own /unregister endpoint sits in the except handler without protection; if it raises, the daemon thread exits and health checking stops silently. It also does an unnecessary self-HTTP call and uses 'url' that may be unbound.

**Recommendation:** Remove services directly from the dict under a lock, and wrap the loop body in try/except.

### SEC-008 — Blind SSRF through registry health checks
- **Severity:** Medium  
- **Category:** security  
- **CWE:** CWE-918  
- **OWASP:** A10:2021 Server-Side Request Forgery  
- **Location:** `registry.py` lines 79-96

**Description:** The health checker issues GET <registered url>/health every 5 s. Because registration is unauthenticated and the URL is unvalidated, an attacker can make the registry probe internal hosts/ports or cloud metadata endpoints.

**Recommendation:** Validate and allow-list registered hosts, block link-local/metadata ranges, and require authenticated registration.

### SEC-009 — Registry responses trusted blindly for downstream calls
- **Severity:** Medium  
- **Category:** security  
- **CWE:** CWE-345  
- **OWASP:** A08:2021 Software and Data Integrity Failures  
- **Location:** `ingestion.py; analytics.py` lines ingestion 18-20; analytics 22-23

**Description:** Discovered URLs are used directly in requests.post/get with no verification of identity, so a poisoned registry entry redirects sensor data or analytics queries.

**Recommendation:** Verify service identity (mTLS/token) and pin or allow-list expected hosts.

### SEC-010 — Unauthenticated /ingest with no input validation or rate limiting
- **Severity:** Medium  
- **Category:** security  
- **CWE:** CWE-306 / CWE-20  
- **OWASP:** A01:2021 Broken Access Control  
- **Location:** `ingestion.py` lines 14-23

**Description:** Anyone can submit readings for any device_id. request.get_json() result is forwarded unchecked (None or non-dict bodies are passed through) and there is no authentication of devices or throttling.

**Recommendation:** Authenticate devices (per-device keys), validate schema before forwarding, add rate limiting.

### SEC-011 — Services bind to 0.0.0.0
- **Severity:** Medium  
- **Category:** security  
- **CWE:** CWE-668  
- **OWASP:** A05:2021 Security Misconfiguration  
- **Location:** `db.py; registry.py; ingestion.py; analytics.py` lines db 136; registry 112; ingestion ~48; analytics ~50

**Description:** All services listen on all interfaces, exposing internal-only services (storage, registry) to the whole network.

**Recommendation:** Bind to 127.0.0.1 or a private interface by default (configurable by env var); firewall internal ports.

### SEC-012 — Plaintext HTTP between all components
- **Severity:** Medium  
- **Category:** security  
- **CWE:** CWE-319  
- **OWASP:** A02:2021 Cryptographic Failures  
- **Location:** `all files` lines -

**Description:** Devices, services and the registry communicate over http://. Readings, API keys and registrations can be sniffed or tampered with on the network. The registry also only recognises http:// URLs.

**Recommendation:** Terminate TLS (or use mTLS) for inter-service traffic and support https:// in the registry.

### SEC-013 — Internal error details returned to clients
- **Severity:** Medium  
- **Category:** security  
- **CWE:** CWE-209  
- **OWASP:** A04:2021 Insecure Design  
- **Location:** `db.py; ingestion.py; analytics.py` lines db 112; ingestion 23; analytics 26

**Description:** str(e) from sqlite3/requests exceptions is returned in HTTP responses, leaking internal hostnames, ports, file paths and DB details.

**Recommendation:** Log details server-side and return generic error messages.

### SEC-014 — Weak input validation in /store
- **Severity:** Medium  
- **Category:** security  
- **CWE:** CWE-20  
- **OWASP:** A03:2021 Injection  
- **Location:** `db.py` lines 41-50

**Description:** float() accepts 'nan', 'inf' and '-inf'. Infinity values poison AVG/MIN/MAX and jsonify then emits non-standard 'Infinity' (invalid JSON for many clients). device_id has no length/charset limit and temperature has no plausible range.

**Recommendation:** Use math.isfinite(), enforce a sane range, and limit device_id length/pattern (e.g. ^[A-Za-z0-9_-]{1,64}$).

### BUG-003 — URL normalisation only handles http://
- **Severity:** Low  
- **Category:** quality  
- **CWE:** CWE-20  
- **OWASP:** -  
- **Location:** `registry.py` lines 27-30, 46-47

**Description:** An 'https://host' value becomes 'http://https://host'. Register/unregister normalise differently, and duplicate checks run before normalisation so 'host:1' and 'http://host:1' can both register.

**Recommendation:** Normalise once (urllib.parse) before comparing and support https.

### BUG-004 — Average of 0.0 reported as null
- **Severity:** Low  
- **Category:** quality  
- **CWE:** CWE-253  
- **OWASP:** -  
- **Location:** `analytics.py` lines 29

**Description:** 'round(avg, 2) if avg else None' treats a legitimate 0.0 average as missing.

**Recommendation:** Use 'if avg is not None'.

### BUG-005 — Incorrect HTTP status codes
- **Severity:** Low  
- **Category:** quality  
- **CWE:** CWE-393  
- **OWASP:** -  
- **Location:** `analytics.py; registry.py` lines analytics 26; registry 21, 41

**Description:** Upstream failures return 404 instead of 502/503; invalid input in registry returns 404 instead of 400.

**Recommendation:** Return 502/503 for dependency failures and 400 for bad requests.

### BUG-006 — Registration only at start-up, unbounded retry, no re-registration
- **Severity:** Low  
- **Category:** quality  
- **CWE:** CWE-400  
- **OWASP:** -  
- **Location:** `all services` lines ingestion 26-38; db 119-128; analytics register()

**Description:** The registry is in-memory: after a registry restart or health-check eviction, running services never re-register. register() loops forever with fixed back-off and blocks start-up.

**Recommendation:** Send periodic heartbeats/re-registers, use exponential back-off, and run registration in a background thread.

### SEC-015 — Unbounded result set and no rate limiting
- **Severity:** Low  
- **Category:** security  
- **CWE:** CWE-770  
- **OWASP:** A04:2021 Insecure Design  
- **Location:** `db.py` lines 63-75

**Description:** /temp/<device_id> returns every reading with no pagination; combined with open /store the table can grow without limit, enabling resource exhaustion.

**Recommendation:** Add LIMIT/pagination, retention policy and request rate limits.

### SEC-016 — Shared registry dict mutated by multiple threads without locking
- **Severity:** Low  
- **Category:** security  
- **CWE:** CWE-362  
- **OWASP:** A04:2021 Insecure Design  
- **Location:** `registry.py` lines 12, 62-70, 79-97

**Description:** Flask request threads and the health-check thread read/write 'registry' concurrently. load_balancer() can get None from registry.get(name) if an entry is removed between the check and the call, raising TypeError (HTTP 500).

**Recommendation:** Protect with a threading.Lock and fetch the list once (lst = registry.get(name); if not lst: 404).

### SEC-017 — Flask development server used as the runtime
- **Severity:** Low  
- **Category:** security  
- **CWE:** CWE-489 / CWE-1188  
- **OWASP:** A05:2021 Security Misconfiguration  
- **Location:** `all services` lines db 136; registry 112; ingestion ~48; analytics ~50

**Description:** app.run() is not hardened for production (no worker model, limited DoS resilience).

**Recommendation:** Deploy under gunicorn/uwsgi behind a reverse proxy.

### SEC-018 — Non-constant-time API key comparison
- **Severity:** Low  
- **Category:** security  
- **CWE:** CWE-208  
- **OWASP:** A02:2021 Cryptographic Failures  
- **Location:** `db.py` lines 19

**Description:** '==' on secrets enables timing side channels (low practical risk, but easy to fix once check_key is used).

**Recommendation:** Use hmac.compare_digest().

### SEC-019 — SQLite connections not closed on error paths
- **Severity:** Low  
- **Category:** security  
- **CWE:** CWE-404  
- **OWASP:** A04:2021 Insecure Design  
- **Location:** `db.py` lines 23-32, 52-59, 65-71, 80-84, 90-93

**Description:** conn.close() is not in try/finally or a context manager, so an exception leaks the connection/file handle.

**Recommendation:** Use contextlib.closing(sqlite3.connect(DB)) or a per-request connection helper.

### SEC-020 — Missing handling of non-JSON / null request bodies
- **Severity:** Low  
- **Category:** security  
- **CWE:** CWE-20  
- **OWASP:** A04:2021 Insecure Design  
- **Location:** `registry.py; ingestion.py` lines registry 17, 37; ingestion 16

**Description:** request.get_json() can return None; data.get(...) then raises AttributeError -> HTTP 500, an easy error trigger and noisy logs.

**Recommendation:** Use get_json(silent=True) and return 400 if the result is not a dict.

### BUG-007 — Dead / commented-out code and unfinished TODOs
- **Severity:** Info  
- **Category:** quality  
- **CWE:** CWE-561  
- **OWASP:** -  
- **Location:** `db.py` lines 66-67, 114-116, 130

**Description:** Commented parameterised query, unused check_key and verify_identity stub, and TODO blocks indicate incomplete security work.

**Recommendation:** Remove dead code and track the TODOs as issues.

### SEC-021 — Database file shipped alongside source
- **Severity:** Info  
- **Category:** security  
- **CWE:** CWE-538  
- **OWASP:** A05:2021 Security Misconfiguration  
- **Location:** `data.db` lines -

**Description:** A populated SQLite file (data.db) is in the project; if committed to a repo it exposes stored data. Contents were not inspected in this scan.

**Recommendation:** Exclude via .gitignore, and keep runtime data out of version control.

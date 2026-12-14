# Static Analysis Report

**Files:** analytics_1.py, db_1.py, ingestion_1.py, registry_1.py, temp_1.py, report.txt, data_1.db (not parsed)

| Severity | Count |
|---|---|
| Critical | 0 |
| High | 3 |
| Medium | 8 |
| Low | 9 |
| Info | 3 |

**Total: 23**

## Findings overview

| ID | Severity | CWE | Title | Location |
|---|---|---|---|---|
| SA-001 | High | CWE-306 / CWE-345 | Unauthenticated service registry allows service hijacking | `registry_1.py:15` |
| SA-002 | High | CWE-88 / CWE-918 / CWE-200 | Unauthenticated /ping: argument injection, internal network probing, output disclosure | `registry_1.py:104` |
| SA-003 | High | CWE-306 / CWE-862 | Storage and analytics endpoints are unauthenticated (only /admin/purge is protected) | `db_1.py:37` |
| SA-004 | Medium | CWE-306 / CWE-20 | Ingestion endpoint is open and forwards unvalidated input | `ingestion_1.py:14` |
| SA-005 | Medium | CWE-22 / CWE-200 | Unauthenticated file export with user-controlled filename | `db_1.py:105` |
| SA-006 | Medium | CWE-918 | Blind SSRF via attacker-supplied registry URLs | `registry_1.py:87` |
| SA-007 | Medium | CWE-20 / CWE-1284 | NaN/Infinity and out-of-range temperatures accepted | `db_1.py:48` |
| SA-008 | Medium | CWE-754 / CWE-456 | Health checker only tests the last service of each name (indentation bug) and can raise UnboundLocalError | `registry_1.py:84` |
| SA-009 | Medium | CWE-248 / CWE-755 | Health-check thread dies on first unhandled exception | `registry_1.py:93` |
| SA-010 | Medium | CWE-362 | Shared registry dict mutated from multiple threads without locking | `registry_1.py:63` |
| SA-011 | Medium | CWE-209 | Raw exception text returned to clients | `ingestion_1.py:23` |
| SA-012 | Low | CWE-20 / CWE-703 | Registration payload not validated; wrong status codes | `registry_1.py:18` |
| SA-013 | Low | CWE-319 | Plaintext HTTP between all components, including the API key | `db_1.py:16` |
| SA-014 | Low | CWE-307 / CWE-755 | API key check: no brute-force protection; non-ASCII header can raise TypeError | `db_1.py:21` |
| SA-015 | Low | CWE-1327 / CWE-489 | Flask development server bound to 0.0.0.0 in every service | `registry_1.py:113` |
| SA-016 | Low | CWE-404 / CWE-772 | SQLite connections not closed on error paths | `db_1.py:57` |
| SA-017 | Low | CWE-770 | Unbounded query results and request sizes | `db_1.py:68` |
| SA-018 | Low | CWE-476 / CWE-755 / CWE-480 | Analytics: falsy-zero bug, unhandled parse errors, wrong status code | `analytics_1.py:29` |
| SA-019 | Low | CWE-400 / CWE-754 | Health checks treat any HTTP response as online; serial 5 s timeouts | `registry_1.py:89` |
| SA-020 | Low | CWE-754 | https:// URLs are mangled and registry state is volatile | `registry_1.py:30` |
| SA-021 | Info | CWE-200 | Service names enumerable without authentication | `registry_1.py:57` |
| SA-022 | Info | CWE-89 (latent) | Commented-out string-concatenated SQL left in source | `db_1.py:72` |
| SA-023 | Info | CWE-538 | Database and sample export file shipped alongside source | `report.txt:-` |

## Details

### SA-001 · High · Unauthenticated service registry allows service hijacking
- **CWE:** CWE-306 / CWE-345  |  **Category:** Access Control  |  **Confidence:** High
- **Locations:** `registry_1.py:15`, `registry_1.py:35`
- **Description:** /register and /unregister require no authentication. Anyone who can reach port 5000 can register a rogue 'storage_service' or 'ingestion_service' (random.choice load-balances to it) or unregister legitimate ones. Sensor data is then silently redirected to the attacker and analytics can be fed forged values.
- **Remediation:** Require a shared secret/mTLS or signed registrations for write endpoints; bind the registry to an internal interface; validate that name is in an allow-list.

### SA-002 · High · Unauthenticated /ping: argument injection, internal network probing, output disclosure
- **CWE:** CWE-88 / CWE-918 / CWE-200  |  **Category:** Injection  |  **Confidence:** High
- **Locations:** `registry_1.py:104`
- **Description:** The 'host' query parameter is passed to the ping binary unvalidated. There is no shell, so classic command injection is not possible, but a value beginning with '-' is parsed as an option (argument injection), and any internal host/IP can be probed and its ping output returned (network reconnaissance/SSRF-like). subprocess.TimeoutExpired and FileNotFoundError are not handled and produce 500s.
- **Remediation:** Remove the endpoint (it is not needed for service discovery). If kept: require auth, validate host with ipaddress/hostname regex, pass '--' before the host, catch exceptions.

### SA-003 · High · Storage and analytics endpoints are unauthenticated (only /admin/purge is protected)
- **CWE:** CWE-306 / CWE-862  |  **Category:** Access Control  |  **Confidence:** High
- **Locations:** `db_1.py:37`, `db_1.py:65`, `db_1.py:81`, `analytics_1.py:19`
- **Description:** /store (write), /temp/<id> and /stats (read), /export and /health on the storage service, and /average on analytics have no authentication or authorization. Anyone with network access can insert forged readings or read all data. The code's own TODO ('Access Control') confirms this is unfinished. ingestion_service also forwards to /store without any credential.
- **Remediation:** Enforce API-key/JWT/mTLS on all non-health routes; have ingestion send a service credential; apply per-device authorization.

### SA-004 · Medium · Ingestion endpoint is open and forwards unvalidated input
- **CWE:** CWE-306 / CWE-20  |  **Category:** Access Control  |  **Confidence:** High
- **Locations:** `ingestion_1.py:14`
- **Description:** /ingest accepts any JSON from anyone and relays it to storage. There is no auth, schema check, rate limit or body-size limit (no MAX_CONTENT_LENGTH), enabling data poisoning and resource exhaustion. A missing or non-JSON body is forwarded as null.
- **Remediation:** Authenticate devices, validate the schema before forwarding, set MAX_CONTENT_LENGTH and rate limits.

### SA-005 · Medium · Unauthenticated file export with user-controlled filename
- **CWE:** CWE-22 / CWE-200  |  **Category:** Path Handling  |  **Confidence:** Medium
- **Locations:** `db_1.py:105`
- **Description:** 'file' is user-controlled. send_from_directory uses safe_join, so '../' traversal is blocked in current Flask/Werkzeug versions, but every file placed in ./exports is downloadable by anyone and exposure depends entirely on that library behaviour. The default 'report.txt' is a hint that this folder holds reports.
- **Remediation:** Require auth, serve only files from an explicit allow-list or by opaque ID, keep sensitive files out of the exports directory, and pin Flask/Werkzeug versions.

### SA-006 · Medium · Blind SSRF via attacker-supplied registry URLs
- **CWE:** CWE-918  |  **Category:** SSRF  |  **Confidence:** High
- **Locations:** `registry_1.py:87`, `ingestion_1.py:19`
- **Description:** Registered URLs are not validated (scheme, host, port). The registry's health checker issues GET <url>/health to whatever was registered, and ingestion/analytics call whatever URL discover() returns, so an attacker can make these services send requests to internal addresses (cloud metadata, other internal services).
- **Remediation:** Allow-list hosts/networks for registrations, validate scheme and port, block link-local/metadata ranges, and authenticate registration.

### SA-007 · Medium · NaN/Infinity and out-of-range temperatures accepted
- **CWE:** CWE-20 / CWE-1284  |  **Category:** Input Validation  |  **Confidence:** High
- **Locations:** `db_1.py:48`
- **Description:** float() accepts 'nan', 'inf', '-inf' (and JSON NaN/Infinity, and booleans). An 'inf' value stored in SQLite makes AVG/MAX infinite, and jsonify then emits non-standard JSON ('Infinity') which breaks clients. A single bad row corrupts the analytics. device_id has no length limit.
- **Remediation:** Reject non-finite values with math.isfinite, enforce a plausible range, reject bool, cap device_id length/charset.

### SA-008 · Medium · Health checker only tests the last service of each name (indentation bug) and can raise UnboundLocalError
- **CWE:** CWE-754 / CWE-456  |  **Category:** Logic Error  |  **Confidence:** High
- **Locations:** `registry_1.py:84`
- **Description:** The try/except block is outside the inner 'for service' loop, so only the last 'url' of each service name is checked; other instances are never health-checked or evicted. If a list is empty (race) 'url' is stale or undefined.
- **Remediation:** Indent the try/except inside the inner loop and bind url per iteration.

### SA-009 · Medium · Health-check thread dies on first unhandled exception
- **CWE:** CWE-248 / CWE-755  |  **Category:** Reliability  |  **Confidence:** High
- **Locations:** `registry_1.py:93`
- **Description:** requests.delete() to the registry itself is outside any try/except. If it fails (timeout, connection error) the daemon thread terminates silently and no further health checking occurs, leaving dead services in the registry forever.
- **Remediation:** Wrap the loop body in try/except Exception with logging; call the registry dict directly under a lock instead of an HTTP self-call.

### SA-010 · Medium · Shared registry dict mutated from multiple threads without locking
- **CWE:** CWE-362  |  **Category:** Concurrency  |  **Confidence:** High
- **Locations:** `registry_1.py:63`, `registry_1.py:12`
- **Description:** Flask request threads and the health-check thread read/modify 'registry' concurrently. load_balancer() does random.choice(registry.get(name)) after a separate existence check, so a concurrent unregister can yield TypeError/IndexError (500).
- **Remediation:** Guard the dict with threading.Lock, copy lists before choosing, and handle empty results.

### SA-011 · Medium · Raw exception text returned to clients
- **CWE:** CWE-209  |  **Category:** Information Disclosure  |  **Confidence:** High
- **Locations:** `ingestion_1.py:23`, `analytics_1.py:26`
- **Description:** Ingestion returns str(e) with HTTP 500 and analytics returns str(e) with 404, leaking internal service URLs, hostnames and library error details.
- **Remediation:** Log details server-side; return generic messages and appropriate codes (502/503 for upstream failures).

### SA-012 · Low · Registration payload not validated; wrong status codes
- **CWE:** CWE-20 / CWE-703  |  **Category:** Input Validation  |  **Confidence:** High
- **Locations:** `registry_1.py:18`
- **Description:** request.get_json() may return None (AttributeError -> 500); a non-string url crashes .startswith(). Bad input returns 404 instead of 400. Same pattern in /unregister.
- **Remediation:** Validate JSON type and field types; return 400.

### SA-013 · Low · Plaintext HTTP between all components, including the API key
- **CWE:** CWE-319  |  **Category:** Transport Security  |  **Confidence:** High
- **Locations:** `db_1.py:16`, `temp_1.py:7`
- **Description:** All inter-service and device traffic uses http://. The X-API-Key for /admin/purge and all sensor data cross the network unencrypted and can be sniffed or modified.
- **Remediation:** Terminate TLS (or mTLS) on every service; use HTTPS URLs.

### SA-014 · Low · API key check: no brute-force protection; non-ASCII header can raise TypeError
- **CWE:** CWE-307 / CWE-755  |  **Category:** Authentication  |  **Confidence:** Medium
- **Locations:** `db_1.py:21`
- **Description:** There is no rate limiting/lockout on /admin/purge. hmac.compare_digest raises TypeError for non-ASCII str inputs, so a crafted X-API-Key header triggers a 500 instead of 401. A destructive DELETE-all is guarded only by this one static key.
- **Remediation:** Compare bytes (encode with utf-8), add rate limiting, consider scoped/rotating credentials and an audit log for purges.

### SA-015 · Low · Flask development server bound to 0.0.0.0 in every service
- **CWE:** CWE-1327 / CWE-489  |  **Category:** Configuration  |  **Confidence:** High
- **Locations:** `registry_1.py:113`, `db_1.py:141`, `ingestion_1.py:54`, `analytics_1.py:51`
- **Description:** app.run(host='0.0.0.0') exposes the Werkzeug dev server on all interfaces; it is not hardened for production or untrusted networks.
- **Remediation:** Run behind gunicorn/uWSGI, bind internal services to private interfaces, firewall ports 5000-5003.

### SA-016 · Low · SQLite connections not closed on error paths
- **CWE:** CWE-404 / CWE-772  |  **Category:** Resource Management  |  **Confidence:** High
- **Locations:** `db_1.py:57`
- **Description:** Connections are opened and closed manually without try/finally or context managers; an exception between connect and close (e.g. locked DB) leaks the handle.
- **Remediation:** Use contextlib.closing / with blocks.

### SA-017 · Low · Unbounded query results and request sizes
- **CWE:** CWE-770  |  **Category:** Denial of Service  |  **Confidence:** High
- **Locations:** `db_1.py:68`
- **Description:** /temp/<device_id> returns every reading with no pagination/limit; no request size limits exist on any service.
- **Remediation:** Add LIMIT/offset, time-range filters and MAX_CONTENT_LENGTH.

### SA-018 · Low · Analytics: falsy-zero bug, unhandled parse errors, wrong status code
- **CWE:** CWE-476 / CWE-755 / CWE-480  |  **Category:** Logic Error  |  **Confidence:** High
- **Locations:** `analytics_1.py:29`
- **Description:** 'round(avg,2) if avg else None' returns None for an average of exactly 0.0. res.json()['avg'] KeyError/ValueError is not caught (500). Upstream failure is reported as 404.
- **Remediation:** Use 'avg is not None', catch ValueError/KeyError, return 502/503.

### SA-019 · Low · Health checks treat any HTTP response as online; serial 5 s timeouts
- **CWE:** CWE-400 / CWE-754  |  **Category:** Reliability  |  **Confidence:** Medium
- **Locations:** `registry_1.py:89`
- **Description:** res status is never checked, so a service answering 500 stays registered. Checks run serially, so many dead registered URLs delay the whole cycle.
- **Remediation:** Check res.ok, use shorter timeouts/concurrency, cap registrations.

### SA-020 · Low · https:// URLs are mangled and registry state is volatile
- **CWE:** CWE-754  |  **Category:** Reliability  |  **Confidence:** High
- **Locations:** `registry_1.py:30`
- **Description:** Any URL not starting with 'http://' gets 'http://' prepended (https://x -> http://https://x). Registry is in-memory and services register only once at startup, so a registry restart permanently drops them.
- **Remediation:** Parse with urllib.parse, accept http/https, add periodic re-registration/heartbeat or persistent storage.

### SA-021 · Info · Service names enumerable without authentication
- **CWE:** CWE-200  |  **Category:** Information Disclosure  |  **Confidence:** High
- **Locations:** `registry_1.py:57`
- **Description:** /services lists all registered service names.
- **Remediation:** Restrict to authenticated callers.

### SA-022 · Info · Commented-out string-concatenated SQL left in source
- **CWE:** CWE-89 (latent)  |  **Category:** Code Quality  |  **Confidence:** High
- **Locations:** `db_1.py:72`
- **Description:** The active query is correctly parameterized (no SQL injection today), but the commented f-string version is a SQL injection pattern that could be re-enabled by mistake.
- **Remediation:** Delete the dead code.

### SA-023 · Info · Database and sample export file shipped alongside source
- **CWE:** CWE-538  |  **Category:** Configuration  |  **Confidence:** Medium
- **Locations:** `report.txt:-`
- **Description:** data_1.db and report.txt were supplied with the code. Contents of the .db were not analyzed here; ensure runtime data and exports are excluded from version control/artifacts.
- **Remediation:** Add *.db and exports/ to .gitignore; review for sensitive data.

## Notes
- No hardcoded secrets, `debug=True`, `shell=True`, `eval/exec` or pickle usage found.
- SQL queries in use are parameterized.
- Line numbers refer to the first matching line of each location.
# Project analysis notes for the report

## 10 assets
Complaint records; tracking codes; AES key; admin credentials; SQLite database; audit log; application source; session cookie; host computer; backup copies.

## Threats and vulnerabilities (examples)
Threats: insider abuse, credential guessing, phishing, ransomware, spyware/keylogger, SQL injection, XSS, MITM, denial of service, session hijacking. Vulnerabilities: weak passwords, missing MFA, no TLS if remote, access-control errors, unsafe input, insecure sessions, unpatched host, excessive permissions, exposed backups, sensitive logging.

## CIA mapping
Complaint records: C/I/A; AES key: C/I/A; credentials: C/I; tracking codes: C; audit: I/A; source: I/A; session: C/I; host: I/A; backups: C/I/A; traffic: C/I/A.

## 15 security rules
1 HTTPS for deployment. 2 Admin MFA. 3 Salted slow password hashing. 4 Least privilege. 5 Encrypt stored complaints. 6 Store/back up keys separately. 7 Parameterized SQL. 8 Escape output. 9 Rate-limit login/submission. 10 Secure HttpOnly/SameSite cookies. 11 Session timeout. 12 Audit administrative changes. 13 Restrict admin routes. 14 Patch dependencies and host. 15 Minimize identifying information.

## Malware analysis
**Ransomware:** commonly progresses through initial access, execution, persistence/privilege escalation, file encryption and extortion; harms availability and possibly confidentiality. Defences: backups, patching, least privilege, endpoint monitoring, tested recovery.
**Trojan:** masquerades as legitimate software/file, execution can lead to persistence or data theft. Defences: software allowlisting, verified sources, endpoint protection, MFA.
**Spyware/keylogger:** secretly records user activity/credentials and may exfiltrate data. Defences: endpoint detection, clean browser extensions, least privilege, MFA.

## Network attacks & safeguards
MITM: intercept/alter traffic; TLS, certificate validation and VPN on untrusted networks. DoS: resource exhaustion; rate limiting, upstream filtering and monitoring. Session hijacking: token theft; TLS, HttpOnly/SameSite, expiry/rotation and MFA.

## Network diagram (text)
Student browser -> HTTPS -> Firewall/reverse proxy/rate limit -> Flask app -> encrypted SQLite
Admin browser -> HTTPS + MFA in production -> protected admin routes -> audit/monitoring

## Web attacks
SQL injection: unsafe string concatenation; use parameterized queries. XSS: unsafe output; use contextual escaping and CSP. Broken authentication: weak/stolen credentials; use salted slow hashes, MFA, rate limits and session controls. Attack demo is simulation only and does not execute attack payloads.

## Cryptography
AES-GCM authenticated encryption for complaint text. Altered ciphertext is rejected. A synthetic weak unsalted SHA-256 hash is cracked with a small toy wordlist to illustrate why fast hashes are unsuitable for passwords. Admin password uses PBKDF2-HMAC-SHA256 with salt and 240,000 iterations.

## Limitations
Local-only educational prototype, no identity fields, but anonymity is not guaranteed against device/network/server logging. Production needs TLS, MFA, throttling, robust key management, secure backups, monitoring and independent review.

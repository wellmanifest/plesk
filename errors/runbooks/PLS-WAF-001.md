# PLS-WAF-001: ModSecurity / Fail2Ban self-ban during multi-domain probes

## Error DSL

```log-error-dsl
{"category": "RUNTIME", "causes": ["Multi-domain HTTP scanners throttled per hostname instead of shared origin IP", "Aggressive dotfile/sensitive-path probing (/.env, /.git/config, /private/config.php) triggering plesk-modsecurity and Fail2Ban", "Missing origin circuit breaker continuing after Connection refused (Errno 111) or HTTP 403/429"], "code": "PLS-WAF-001", "doNot": ["Do not ignore Errno 111 / HTTP 403 storms in passive security sensors", "Do not bypass Fail2Ban globally or disable ModSecurity server-wide"], "meaning": "Automated multi-domain probes sharing one Plesk origin IP triggered WAF (ModSecurity) and Fail2Ban jails, locking out the operator IP on ports 22/80/443/8443.", "owner": "wellmanifest/plesk", "relatedEventTypes": ["error_raised", "circuit_breaker_tripped"], "remediation": ["Rate-limit external probes per resolved origin IP (<= 1.0 QPS for shared Plesk origins)", "Enable OriginCircuitBreaker (halt after >=2 Connection refused or >=5 HTTP 403/429) and WAF-safe --skip-sensitive-paths mode when scanning hosted vhosts", "Inspect active jails from KVM console via fixplesk rescue triage / fixplesk rescue unban", "Add trusted operator/monitoring CIDR to Fail2Ban ignoreip only via approved change"], "schema": "wellmanifest.logs/error/v1", "severity": "ERROR", "title": "ModSecurity / Fail2Ban self-ban during multi-domain probes", "verification": ["fixplesk cotutorial doctor reports TCP open on SSH and HTTPS", "lockerless ssh ls confirms authorized operator host entry"], "version": 1}
```

## Situation

When scanning many domains hosted on a single Plesk origin IP (`nginx`/`apache2`
+ `plesk-modsecurity` + `fail2ban`), per-hostname throttling multiplies request
rate by the number of vhosts. Repeated `/.env` or `/.git/config` probes trigger
ModSecurity 403 rules and escalate into Fail2Ban host bans blocking SSH (`22`),
HTTP/HTTPS (`80`/`443`), and Plesk Panel (`8443`).

## Safe resolution

1. Run `fixplesk cotutorial doctor` on the workstation to verify reachability and
   Lockerless readiness before any remote step.
2. In the VPS KVM console run `fixplesk rescue triage --format text` and
   `fixplesk rescue unban` to list banned jails/IPs and selectively unban.
3. Keep external probes throttled by **origin IP** (`<= 1.0 QPS`), wire an
   `OriginCircuitBreaker`, and pass `--skip-sensitive-paths` unless authorized
   dotfile testing is explicitly scheduled.

## Verification

- fixplesk cotutorial doctor reports TCP open on SSH and HTTPS
- lockerless ssh ls confirms authorized operator host entry

## Do not

- Do not ignore Errno 111 / HTTP 403 storms in passive security sensors
- Do not bypass Fail2Ban globally or disable ModSecurity server-wide

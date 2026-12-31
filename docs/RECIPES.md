# Plesk operational recipes

Each recipe names the actor plane, the effect, the verification and the cleanup.
A mutating recipe requires an approved change window and a stored rollback plan.

## R1. Create an admin API key and store it in the vault

Actor: Plesk administrator (Basic Auth with admin credentials from the vault).
Effect: write. Root: no (REST admin API).

```http
POST /api/v2/auth/keys
Content-Type: application/json

{"login":"admin","description":"{{purpose}}","ips":["{{allowed_ip}}"]}
```

- The response returns the key once. Pipe it directly into
  `lockerless put --name {{vault_entry}} --origin https://{{host}}:8443 --field api_key --value-stdin`.
- Do not print the key. Do not store it in a DAG payload or a ticket.
- If the key is for a process on a different host, list every allowed IP.
- The key value is returned as a UUID; a numeric path segment on delete is a key
  id, not the key value.

Verification: `GET /api/v2/server` with `X-API-Key` returns HTTP 200.

Cleanup: revoke unused keys with `DELETE /api/v2/auth/keys/{{id_or_key}}` or the
XML API `secret_key delete`. There is no REST list endpoint.

## R2. Ensure a subdomain with the expected docroot

Actor: subscription or admin REST. Effect: write.

1. Read the current state:
   `GET /api/v2/domains?name={{host}}`.
2. If absent, create it:
   ```json
   POST /api/v2/domains
   {
     "name": "{{host}}",
     "description": "{{description}}",
     "hosting_type": "virtual",
     "parent_domain": {"id": {{parent_domain_id}}},
     "hosting_settings": {"www_root": "{{relative_docroot}}"}
   }
   ```
3. If present but the docroot differs, update it with
   `PUT /api/v2/domains/{{id}}` and `hosting_settings.www_root`.
4. Confirm PHP if required: `GET /domains/{{id}}/php`; update with
   `PUT /domains/{{id}}/php` when the handler/version is wrong.

Verification: `GET /domains/{{id}}` returns the expected absolute `www_root`;
the document root serves the expected file over HTTPS.

Cleanup: `DELETE /domains/{{id}}` for a temporary domain, then run R8.

## R3. Ensure DNS A records and verify the authoritative zone

Actor: REST DNS API. Effect: write. External DNS: Cloudflare module.

1. `GET /api/v2/dns/records?domain={{domain}}`.
2. For each required host, compare the A record value with the origin IP.
3. Create a missing record with
   `POST /api/v2/dns/records?domain={{domain}}` and
   `{"type":"A","host":"{{host}}","value":"{{origin_ip}}","ttl":300}`.
4. Update a wrong record with `PUT /api/v2/dns/records/{{id}}`.
5. Verify both authoritative nameservers, not a resolver cache, and inspect the
   complete answer set:
   ```bash
   dig +noall +answer @{{ns1}} {{host}} A
   dig +noall +answer @{{ns2}} {{host}} A
   ```
6. If the answer differs from the Plesk zone after the module export, the full
   answer set contains both the old and new address, or repeated queries rotate
   between a single old and single new value, stop and record `PLS-DNS-002`.
   Retry the module sync/UI; a rotating answer may be a provider load balancer
   the module does not own. Do not edit Cloudflare directly unless the
   direct-provider exception is recorded (PLS-021).

Before editing, check delegation with `dig NS {{domain}} +short`. If the domain
is delegated to Cloudflare, the registrar DNS panel is not authoritative
(PLS-DNS-003).

Cleanup: `DELETE /api/v2/dns/records/{{id}}`. If the external provider keeps an
orphaned record after a Plesk domain deletion, see R8 and the pitfalls page.

## R4. Issue a certificate for exact SANs

Preferred actor: root administrator. Effect: write/root. Approval: required.

```bash
plesk ext sslit --certificate -issue -domain {{host}} -secure-domain -challenge http
```

- This CLI is root-only. Do not try it through the subscription-user exec API.
- It issues exactly the requested domain (no implicit wildcard, mail or webmail
  unless the selected product requires them).
- Add `-challenge http` only when the domain resolves to the host and port 80 is
  reachable; otherwise use the DNS challenge supported by the DNS integration.
- **Prerequisite (PLS-TLS-003):** the public A/AAAA for every SAN must already
  reach this Plesk origin. HTTP-01 cannot validate on the old server. If the
  public DNS still points elsewhere, complete the cutover first or use DNS-01
  through the approved module; do not submit an HTTP-01 order early.
- Respect Let's Encrypt rate limits. Do not use the production CA for repeated
  experiments if a staging CA is available.

Verify:
```bash
openssl s_client -servername {{host}} -connect {{host}}:443 </dev/null \
  | openssl x509 -noout -subject -issuer -dates -ext subjectAltName
curl --fail --silent --show-error https://{{host}}/
```

PVS: the certificate SAN equals the intended host; the issuer is the expected CA;
the expiry is beyond the policy minimum; HTTPS returns 200 with the expected
security headers.

### R4b. UI session fallback

If the root CLI is not available, use the panel UI with an approved operator:

1. Create a session with `POST /server/session` and `skip_mfa` only for the exact
   approved operator action.
2. Open the single-use URL. Treat the session id as a secret.
3. Open the domain certificate page; use the UI checkboxes to deselect
   `www`, mail/webmail and wildcard SANs that are not intended.
4. Read the forgery token from
   `<meta name="forgery_protection_token" content="...">`.
5. Do not automate the raw `install` endpoint relying on `validate*` flags:
   Plesk 18 / SSL It 1.x can still add `www`, mail/webmail and a wildcard
   and produce an ACME `malformed` order. If exact SANs are required, use R4.

## R5. Stage, activate and roll back a release

Actor: subscription user, usually through the REST exec API. Effect: write.

1. Build and stage a new release in a private directory:
   `deploy-preview.sh stage {{version}}`.
2. Verify the staged manifest:
   `find portal docs products services -type f -print0 | sort -z | xargs -0 sha256sum`
   compared with `.staged-sha256`.
3. Activate atomically:
   `ONMYKEY_BUNDLE_ROOT={{release_root}} deploy-preview.sh activate {{version}}`.
4. Keep the previous release and a rollback command:
   `deploy-preview.sh rollback {{previous_version}}`.

Permissions: the web server group needs traverse access on every directory.
When copying a release as a subscription user, prefer hardlinks (`cp -al`) to
preserve file group/mode; set directory modes so the web server can traverse
without exposing files. Do not edit an active release to add files; rebuild,
stage and activate a new release.

Verification: `readlink current`, `.staged-sha256` comparison, 23/23 public
checks, status endpoint version, rollback rehearsal.

## R6. Rotate the subscription FTP password

Actor: admin REST. Effect: write. Secret: generated in memory.

1. Generate a strong password in memory; never print it.
2. Store it first:
   `lockerless put --name {{vault_entry}} --origin https://{{host}}:8443 --type login_host --host {{host}} --username {{ftp_login}} --password-stdin`.
3. Update Plesk:
   ```json
   PUT /api/v2/domains/{{subscription_domain_id}}
   {"hosting_type":"virtual","hosting_settings":{"ftp_login":"{{ftp_login}}","ftp_password":"{{password}}"}}
   ```
4. Verify from a network that allows FTP, not only from the API host; a network
   timeout is not evidence that the credential is wrong.

Cleanup: if a password leaked, revoke it and store the replacement before the
old value is removed from the vault.

## R7. Publish and verify a public host

Actor: read-only. Effect: read.

- DNS: both authoritative NS return the origin IP.
- HTTPS: 200, expected certificate SAN/issuer/expiry, CSP and HSTS present.
- Favicon and status endpoints where the site provides them.
- Release checksum and current symlink.
- Record the observed values and a receipt; mark browser visual verification
  separately and do not claim it from HTTP checks alone.

## R8. Clean up a temporary domain and its DNS

Actor: admin REST and the DNS integration. Effect: write.

1. `DELETE /api/v2/domains/{{id}}`.
2. Wait for DNS to settle and query both authoritative nameservers.
3. If an orphaned external A record remains, reconcile it through the Plesk DNS
   zone: add the same A record with `POST /dns/records`, wait for the module to
   sync, then delete it with `DELETE /dns/records/{{id}}`; verify both
   authoritative NS are empty.
4. Remove any temporary docroot through the subscription `exec` API.
5. Do not delete shared docroots or shared release trees with a temporary domain.

PVS: no temp domain in `GET /domains`, no temp record in `GET /dns/records`, both
authoritative NS empty, production checks still pass.

PVS: no temp domain in `GET /domains`, no temp record in `GET /dns/records`, both
authoritative NS empty, production checks still pass.

**Pre-existing orphan caveat:** if the external record predates the module
mapping, the add/sync/delete sequence above may create and remove a new mapped
record while the original survives. Compare the module `CFIdentifier` before and
after; if the old answer persists, stop and use `PLS-DNS-004`.

## R9. Troubleshoot an SSL It malformed order

Symptom: the panel returns HTTP 200 with an `actionMessages` error and the ACME
server reports `malformed`, e.g.:

```
Domain name "www.example" is redundant with a wildcard domain in the same request
```

1. Capture the install response and the domain id; do not infer success from the
   HTTP status.
2. Inspect the domain proxy page for `secureDomainCapabilities` and
   `zoneWildcardConfig`. A true `zoneConfiguredForWildcardDnsChallenge` often
   means a wildcard SAN is being selected.
3. Do not assume the `validate*` form fields control the order; in the tested
   version they did not.
4. Use R4 (root CLI exact SANs) or reproduce the UI flow with an approved
   operator.
5. Clean up the temporary domain and DNS with R8; an aborted order does not
   issue a certificate but can leave a temporary domain and pending state.

## R10. Deploy to a subscription whose shell is `/bin/false`

Actor: admin REST file API. Effect: write. Approval: required for docroot/mail.

1. Read `GET /domains/{{id}}`; record the system user shell, PHP handler/version,
   mail state and `www_root`. A `/bin/false` shell makes `POST /exec` fail with
   "SSH access is forbidden"; that is a method constraint, not a missing file.
2. If the site does not need mail, disable it with
   `PUT /domains/{{id}}/mail/disable` (approved write).
3. Create the release directories parent-first with
   `POST /domains/{{id}}/fs/mkdir?path={{path}}`; the API is not recursive.
4. Upload each file with
   `PUT /domains/{{id}}/fs/content?path={{path}}` and JSON
   `{"encoding":"base64","content":"{{base64}}"}`; set modes with
   `PUT /domains/{{id}}/fs/chmod?path={{path}}` (`0644` files, `0755` dirs).
5. Point the domain at the release docroot with `PUT /domains/{{id}}` and
   `hosting_settings.www_root`; do not create a `current` symlink through the
   file API when the shell is unavailable. Use an explicit release directory.
6. Verify through the origin and then public HTTPS:
   ```bash
   curl --resolve {{host}}:443:{{origin_ip}} https://{{host}}/
   curl --fail --silent --show-error https://{{host}}/
   ```
   Compare the deployed checksum manifest and record the receipt.

If a login shell is genuinely required, request it as a separate approved change;
do not work around the restriction by writing a wrapper into the docroot.

## R11. Diagnose a pre-existing external record

Actor: admin REST and the DNS module. Effect: read plus a reversible add/delete.
Approval: required for the add and for any import or provider-side change.

1. Snapshot `GET /dns/records?domain={{domain}}` and the module
   `domainRecords` list, including every `CFIdentifier`.
2. Compare the authoritative answer with the Plesk record set. If an old value
   is authoritative but absent from Plesk, it is an orphan or an unmapped
   provider object. Query both `A` and `CNAME`; a surviving CNAME after an
   A-type change shadows the new A.
3. Add the same host/type/value to Plesk with `POST /dns/records`, then export
   once through the module and re-read the module list.
4. If the added record gets a new `CFIdentifier` and the old answer still
   survives after deleting the added record and exporting, the original record
   was not adopted (`PLS-DNS-004`). Stop.
5. Do not import the whole external zone without a before-state, an approval and
   a review of every record that could be overwritten.
6. For a provider-side deletion, record the direct-provider exception under
   `docs/CONFORMANCE.md`; verify both authoritative nameservers afterwards.

## R12. Move the delegation to the Plesk Cloudflare module

Control plane: Plesk DNS, the Cloudflare module and the registrar panel. Effect:
write. Approval: the owner of the domain.

Preconditions: the domain exists in Plesk and its zone holds every record the
domain needs, including mail, SPF and DMARC. The registrar holds only the
delegation; records typed there stop working after the change.

1. Record the present state: `NS`, `DS` and all records in use, with their TTL.
   Records saved in a registrar panel can replace the registrar's default
   records, so compare the complete zone and not only the changed name.
2. Export the zone once with the module (`POST /api/domain/export`). The module
   assigns the name servers; read them from its response. Do not assume that
   they equal those of another domain.
3. Query both assigned name servers directly (see step 7 in `METHODS.md`). Both
   must give the records of the Plesk zone before anything changes at the
   registrar.
4. Query `DS` at the parent registry:

   ```bash
   dig +tcp +norec DS {{domain}} @{{parent_ns}}
   ```

   If it exists, disable DNSSEC at the registrar. Wait until every parent server
   returns no `DS`, then wait at least the `DS` TTL (24 hours if unknown). The
   domain keeps working during the wait (`PLS-DNS-005`).
5. Set the two assigned name servers at the registrar.
6. Verify the delegation at the parent servers and on validating resolvers.
7. Order the HTTP-01 certificate when every SAN reaches the Plesk origin
   (`PLS-TLS-003`).
8. Enable DNSSEC again only when the new provider publishes its `DS` value.

Rollback: before step 5, enable DNSSEC again and leave the delegation as it was.
After step 5, restore the previous name servers; keep the old zone until the new
delegation is verified.

Evidence: the module's assigned name servers, answers with the `aa` flag, the time
at which `DS` left the registry, the delegation and the certificate SANs.

## R13. Update Additional nginx directives / CSP safely and verify reconfiguration

Actor: panel UI admin or authorized root SSH operator (`PLS-016`, `PLS-NGINX-001`..`004`). Effect: write.

1. Ensure the domain's `vhost_nginx.conf` path (`/var/www/vhosts/system/{{host}}/conf/vhost_nginx.conf`) has a timestamped backup before mutation.
2. When `nginxProxyMode=true`, never declare `location /` inside `vhost_nginx.conf` (Plesk already emits `location /` in generated `nginx.conf`); use `location ~ ^/` or a narrower prefix instead (`PLS-NGINX-001`).
3. When setting `Content-Security-Policy`, build the policy from the application's real SPA API (`connect-src`) and CDN/font (`script-src`, `style-src`, `font-src`) origins (`PLS-NGINX-004`), and replace `add_header Content-Security-Policy` idempotently by line (never regex `[^;]*;`) so only one header is emitted.
4. Reconfigure and validate fail-closed (never `>/dev/null 2>&1 || true`, `PLS-NGINX-003`):
   - `/opt/psa/admin/bin/httpdmng --reconfigure-domain {{host}}`
   - `/opt/psa/admin/bin/nginx-config -t`
   - `apache2ctl -t && systemctl reload apache2`
   - `nginx -t && systemctl reload nginx`
   - `plesk db -Ne "SELECT COUNT(*) FROM Configurations WHERE status='error'"` (must equal `0`).
5. Verify externally:
   - `curl -sIL https://{{host}}/` (following redirects) shows HTTP 200 and exactly one `content-security-policy` header.
   - A headless Chromium check against `https://{{host}}/` observes zero CSP violations, zero failed requests, and zero console/page errors.

PVS: `nginx-config -t` and `apache2ctl -t` exit 0, `psa.Configurations` error count is `0`, `curl -sIL` returns a single expected CSP header, and headless browser navigation reports zero CSP/console errors.

## R14. Audit and remediate vhost permissions and nginx ULIMIT via Cotutorial

Actor: `LLM + cotutorial` orchestrator with `OperationLease` + TellMesh/human approval (`PLS-FS-001`..`003`, `PLS-NGINX-005`, `PLS-SSH-001`..`002`). Effect: write/root.

1. **Probe (read-only):** Run `plesk repair fs -n -verbose {{domain}}` (never `-y` before review) and inspect `systemctl show nginx -p LimitNOFILE` plus `worker_rlimit_nofile` via `lockerless ssh connect {{ssh_entry}} -- ...`.
2. **Inspect anomalies:** Check unexpected world-writable (`-perm -0002`), owner-unreadable, or foreign-UID (`root`/`www-data`/container UID) files inside `/var/www/vhosts/{{domain}}/`. Never mask with `chmod 777` or `chown root`.
3. **Human/TellMesh gate:** Review flagged paths (`[ERROR]`/`[INFO]`) and nginx `LimitNOFILE` target; obtain an independent `tmrcpt1.` / `dec_<16hex>` grant bound to exact domain/command scope.
4. **Apply fail-closed:** Repair only the approved domain (`plesk repair fs -y {{domain}}`), write `/etc/systemd/system/nginx.service.d/limit_nofile.conf` (`LimitNOFILE=8192`) + `worker_rlimit_nofile 8192;`, run `systemctl daemon-reload && nginx -t && systemctl reload nginx`.
5. **Verify & receipt:** Re-run `plesk repair fs -n {{domain}}`, `nginx -t`, `systemctl show nginx -p LimitNOFILE`, and `curl -sIL https://{{domain}}/`; emit UriBus actor timeline (`awaiting_human -> approved -> deployed -> verified`).

PVS: `plesk repair fs -n {{domain}}` reports `[OK]`, `LimitNOFILE=8192`, `nginx -t` exits 0, and public HTTPS returns expected content.

## R15. List domains and switch nameservers at `aftermarket.pl` or `premium.pl`

Actor: Lockerless-leased registrar session in a Twinerd/Playwright browser (or
`aftermarket.pl` JSON API when key/secret exist). Effect: read for inventory,
write for NS delegation. Approval: domain owner authorization.

1. **Inventory (read-only):**
   - `aftermarket.pl`: log in via `form[action="/User/Login/"]` on
     `https://www.aftermarket.pl/` (or call `https://json.aftermarket.pl/domain/list`
     with API key/secret from Lockerless), then open `/Domain/List/` and capture
     all domains including Polish IDNs and their current NS values.
   - `premium.pl`: log in via `https://premium.pl/account/login.html`
     (`#premiumpllogin`, `#premiumplpasswd`), then open
     `/domain/list.html?blocked=0&hidden=0&viewtype=dns`.
   - Cross-check candidates against `GET /api/v2/domains` and the Plesk
     `cloudflaredns` module API (`/modules/cloudflaredns/index.php/api/domain`)
     so existing domains and active sibling projects are never clobbered.
2. **DNSSEC and target-zone preflight (`PLS-DNS-005`, `PLS-DNS-006`):**
   - Query `DS` on at least two parent `.pl` servers (`a-dns.pl`, `f-dns.pl`)
     over TCP (`dig +tcp +norec DS {{domain}} @a-dns.pl`). Newly registered
     `aftermarket.pl` domains commonly enable DNSSEC by default (`DS` count 2,
     TTL `86400`). If `DS` is present and the target zone does not serve
     matching keys, disable DNSSEC first and wait until `DS` disappears plus at
     least one full `DS` TTL before continuing.
   - Verify the complete target zone (`A`, `www` `CNAME`, `MX`, `mail`, `TXT`
     SPF, DKIM, `_dmarc`, subdomains) directly on both target nameservers with
     the `aa` flag over TCP.
3. **Obstruction-safe NS submission (no automatic replay):**
   - `aftermarket.pl`: open `/Domain/NS/?domain={{domain}}`. Confirm the exact
     `domain` value, that exactly one domain checkbox is checked, and that
     current `ns1`/`ns2` match the recorded before-state. Dismiss `#mjp_cookie`
     via `"Tylko niezbędne"` and check `elementFromPoint` on
     `button[type="submit"]` so the banner cannot intercept the click. Write an
     exclusive attempt marker file, click submit once, and expect `302` to
     `/Domain/NS2/?md5=...` (`"Operacja w toku"`).
   - `premium.pl`: for self-hosted `ns1`/`ns2.{{domain}}`, ensure glue records
     first via `/host/list.html` and `/host/add.html?name=ns1.{{domain}}`, then
     change NS at `/domain/changens.html?name={{domain}}&type=domain`.
   - Never automatically replay a timed-out POST; perform a fresh GET readback
     instead.
4. **Verify delegation and hold HTTP-01 (`PLS-TLS-003`):**
   - Re-open the registrar NS page to confirm the new NS pair is saved.
   - Poll `a-dns.pl` and `f-dns.pl` (`dig +tcp +norec NS {{domain}} @a-dns.pl`)
     plus validating resolvers (`1.1.1.1`, `8.8.8.8`) until delegation updates.
   - Issue HTTP-01 Let's Encrypt certificates for new subdomains only after
     public DNS resolves every SAN to the Plesk origin IP.

Rollback: restore the recorded previous `ns1`/`ns2` pair at the registrar before
deleting the old DNS zone.

Evidence: saved before/after NS readbacks, attempt marker timestamp (never
credentials or cookies), parent `DS`/`NS` queries, and `aa`-flagged answers from
both target nameservers.

# Plesk methods

All examples use placeholders (`{{host}}`, `{{domain_id}}`, `{{api_key}}`).
Never paste a real key, password, session id or forgery token into a document.

## 1. Plesk REST API v2

Base URL: `https://{{host}}:8443/api/v2`.

Authentication:

- `X-API-Key: {{api_key}}` — secret key created by an administrator, customer or
  reseller. A key can be bound to one or more IP addresses. An unbound admin key
  is a high-risk credential and should not be created casually.
- `POST /auth/keys` creates a key. The caller authenticates with Basic Auth
  (administrator login/password) or an existing admin key. Request fields:
  `login`, `description`, `ip` or `ips` (`[""]` means no IP binding). The
  response contains the key value once; store it in the vault immediately.
- `DELETE /auth/keys/{{key_or_id}}` revokes a key. A numeric path segment is
  read as the numeric key id; otherwise it is the key value. The REST API does
  not expose a list operation for keys; use the XML API `secret_key get_info`
  when a list is required.
- `POST /server/session` creates a single-use panel session token. Body:
  `{"login":"admin","skip_mfa":true}`. It returns an `id`; the login URL is
  `https://{{host}}:8443/enterprise/rsession_init.php?PLESKSESSID={{id}}`.
  The session id is a bearer secret and must not be returned in a DAG result or
  receipt.

Common endpoints:

| Purpose | Request |
| --- | --- |
| List/filter domains | `GET /domains?name={{name}}` |
| Create a subdomain | `POST /domains` with `parent_domain`, `hosting_type: virtual`, `hosting_settings.www_root` |
| Update docroot | `PUT /domains/{{id}}` with `hosting_type: virtual`, `hosting_settings.www_root` |
| Delete a domain | `DELETE /domains/{{id}}` |
| Mail service | `GET /domains/{{id}}/mail`, `PUT /domains/{{id}}/mail/disable` (note: on Plesk Obsidian 18.0.83, `GET /domains/{{subdomain_id}}/mail` can return HTTP 500 on subdomains while the parent domain returns 200) |
| PHP settings | `GET /domains/{{id}}/php` |
| DNS records | `GET /dns/records?domain={{domain}}`, `POST /dns/records?domain={{domain}}`, `PUT/DELETE /dns/records/{{record_id}}` |
| File metadata | `GET /domains/{{id}}/fs?path=...` |
| Create directory | `POST /domains/{{id}}/fs/mkdir?path=...` |
| Upload file | `PUT /domains/{{id}}/fs/content?path=...` with raw octets or JSON `{"encoding":"base64","content":"..."}` |
| chmod | `PUT /domains/{{id}}/fs/chmod?path=...` with `{"mode":"0644"}` |
| Run a command | `POST /domains/{{id}}/exec` with `{"command":["bash","-lc","..."],"fail_on_error":true}` |

`/exec` runs as the subscription system user with the domain document root as
the default working directory. It cannot perform root-only actions such as
`plesk ext sslit` or `plesk bin secret_key`. Note also that Plesk REST API v2
does not expose an authoritative write endpoint for editing Additional nginx
directives (`vhost_nginx.conf`) on an existing domain (`PLS-NGINX-002`).

## 2. Plesk XML API (RPC)

Endpoint: `https://{{host}}:8443/enterprise/control/agent.php` (POST,
`text/xml`). Authentication headers:

```
HTTP_AUTH_LOGIN: {{admin_login}}
HTTP_AUTH_PASSWD: {{admin_password}}
HTTP_AUTH_TYPE: plain
```

Useful operations:

- `secret_key get_info` lists secret keys with id, IP address, description and
  login. It does not expose the key value in the response we use.
- `secret_key delete` removes a key by key value or numeric id.
- `site get` returns hosting properties. **Warning:** it can return
  `ftp_password` in plaintext. Redact property values whose name contains
  `password`, `passwd`, `secret`, `token` or `key` before logging.
- `site set` updates site settings.
- `dns` reads and writes DNS records.
- `extension call` invokes an operation exposed by an installed extension. It
  is not a generic shell and does not replace the extension's documented API.

Prefer REST when the same operation is available. Use XML for the operations
that only exist there, with strict property redaction. Like REST v2, the XML API
does not provide an authoritative write operation for existing-domain
`vhost_nginx.conf` Additional nginx directives (`PLS-NGINX-002`).

## 3. Plesk CLI

CLI runs on the host. Two privilege planes exist:

- **Subscription user** (`{{subscription_user}}`): can operate on its own
  webspace, files and domain content. It cannot run root-only utilities.
- **Root administrator**: can run `plesk bin`, `plesk ext ...`, manage secret
  keys and issue certificates through the extension CLI.

Important commands:

```bash
# Root: list/create/delete XML API secret keys
plesk bin secret_key --list
plesk bin secret_key --create -login admin -ip-address {{ip}} -description '{{purpose}}'

# Root: issue a Let's Encrypt certificate for the exact domain
plesk ext sslit --certificate -issue -domain {{host}} -secure-domain -challenge http

# Root: inspect site/DNS settings
plesk bin site --info {{host}}
plesk bin dns --info {{domain}}

# Root: reconfigure a domain's web server configs fail-closed and validate syntax (`PLS-NGINX-001`..`003`)
/opt/psa/admin/bin/httpdmng --reconfigure-domain {{host}}
/opt/psa/admin/bin/nginx-config -t
plesk repair web -domains-only -y
plesk db -Ne "SELECT COUNT(*) FROM Configurations WHERE status='error'"
apache2ctl -t && systemctl reload apache2
nginx -t && systemctl reload nginx
```

The exact-SAN SSL It CLI is the reliable path when the panel's install form adds
unwanted `www`, mail/webmail or wildcard SANs. The command is root-only; do not
promise it from a subscription-user exec endpoint. Use `httpdmng` /
`plesk repair web` fail-closed (never `|| true`), verify `psa.Configurations`
has `0` error rows, and explicitly reload both `apache2` and `nginx` to eliminate
`AH00670` reload races.

## 4. Plesk panel UI and session tokens

Use the UI only when the required action is UI-only or when a privileged human
confirmation is the intended boundary.

1. Create a single-use session with `POST /server/session` (see above).
2. Open the `rsession_init.php` URL in a browser. The browser becomes the
   authenticated admin session.
3. Read the forgery token from the page:
   `<meta name="forgery_protection_token" content="...">`. It is short-lived and
   must not be logged or reused across sessions.
4. Send the token in the form field `forgery_protection_token` or the header
   `X-Forgery-Protection-Token`, depending on the endpoint. A request without
   the token fails with `Session token has expired` (Zend ForgeryProtection).
5. Never put the session URL or token into a receipt, ticket description or
   chat transcript.

The Plesk panel is a single-page application. Direct navigation can fail with
`ERR_NETWORK_CHANGED`; when that happens, use the authenticated browser request
context for server-rendered HTML and JSON instead of a rendered page, or retry
with a local IPv4 resolver mapping.

## 5. File and exec API

The REST file and exec endpoints are the cleanest way to change domain content
without SSH:

```json
PUT /api/v2/domains/{{domain_id}}/fs/content?path=/var/www/vhosts/{{domain}}/site/index.html
{"encoding":"base64","content":"..."}
```

```json
POST /api/v2/domains/{{domain_id}}/exec
{"command":["bash","-lc","cd /path && ./deploy.sh"],"fail_on_error":true}
```

The command is not run through a shell automatically; wrap shell pipelines in
`bash -lc`. The endpoint rejects a subscription whose system user has no login
shell. The exec user is the subscription user; use a root/privileged channel for
root-only operations.

## 6. Extension APIs

### SSL It

The panel's SSL It install endpoint is:

```
POST /modules/sslit/index.php/index/install/
Content-Type: multipart/form-data
```

The UI sends `FormData` fields such as:

- `id` — the domain id (`siteId` from the certificate page).
- `vendorId` — `letsencrypt.letsencrypt` for Let's Encrypt.
- `productId` — `base` for the Let's Encrypt base product.
- `validateDomain`, `validateWww`, `validateWebMail`, `validateMail`,
  `validateMailWithSan`, `validateDane`, `validateWildcard` — booleans.
- `preferredChallengeType` — `http-01` or `dns-01`.
- `forgery_protection_token`.

Observed limitation (2026-12, Plesk 18, SSL It 1.x): sending explicit
`false`/`0` values, or omitting the false fields, did not prevent the server
from adding `www`, mail/webmail and a wildcard to the Let's Encrypt order. The
ACME server then rejects the order with
`urn:ietf:params:acme:error:malformed` and a message such as
`Domain name "www.example" is redundant with a wildcard domain in the same
request`. Do not build an automation contract on the direct install flags
alone. Use the root `plesk ext sslit --certificate -issue -domain ...` CLI for
exact SANs, or capture and replay the real UI request with its full state.

### Cloudflare DNS extension

The extension exposes a panel API, not a public DNS API:

- `GET /modules/cloudflaredns/index.php/api/domain`
- `POST /api/domain/import` with `{"domainNameList":["{{domain}}"]}`
- `POST /api/domain/export` with `{"domainNameList":["{{domain}}"]}`
- `PUT /api/domain/dns-record/set-proxied`
- `PUT /api/domain/autosync/{{domain_uuid}}`

It also has a settings endpoint `GET/PUT /api/credentials`, but the response is
not a portable Cloudflare API token.

**Integration policy.** When this module is connected, the Plesk DNS zone is the
write plane and the module is the only normal path to Cloudflare. Do not use a
Cloudflare token, dashboard or API unless the direct-provider exception is
recorded under `docs/CONFORMANCE.md`. Do not edit the module database.

The extension performs zone sync; adding a record through the Plesk DNS API
normally reaches Cloudflare. Deleting an orphaned Cloudflare record after a
domain deletion may not propagate: the reliable reconciliation is to add the
same A record back through the Plesk DNS API, wait for the extension, then
delete it through Plesk and wait for both authoritative Cloudflare nameservers
to return no address.

**Module state is not external evidence.** `isSyncEnabled=true`, `isImported`,
`lastOperationName=export` and a success status describe the module's own view.
They do not prove the authoritative zone changed. Always query both delegated
nameservers and compare the complete answer set. If the Plesk zone holds the new
A value and the authoritative answer is still the old address, or both values
are returned as conflicting duplicates, record `PLS-DNS-002` and retry through
the module UI/sync; do not bypass the module or assume propagation. If repeated
queries return a single value that rotates between old and new, suspect a
provider-side load balancer, anycast edge propagation or an unmapped object;
exports may not own it.


**Registrar delegation.** A registrar can be the billing and delegation point
while another provider is the DNS authority. Read the NS set first
(`dig NS {{domain}} +short`). Editing registrar-hosted DNS does not change a
zone delegated to Cloudflare; change the Plesk zone that feeds the module.

**Pre-existing external records are not adopted.** If an external record
predates the module mapping, adding the same host/type/value to Plesk and
exporting creates a new mapping with a new `CFIdentifier`; deleting it removes
only that new mapping. The original record survives and the authoritative
answer still contains the old value. Detect this with a CFIdentifier comparison
and stop looping add/delete (`PLS-DNS-004`). A controlled import may map the
existing record, but it can overwrite unrelated records and needs an approval
and a full before-state; a provider-side deletion needs the recorded exception.
Record-type changes have the same trap: replacing a `CNAME` with an `A` in
Plesk can leave the old CNAME in the provider. Verify both CNAME and A answers;
the surviving CNAME shadows the A (`PLS-DNS-004`).

## 7. Authoritative verification

Do not treat a resolver cache as zone state. For a domain delegated to
Cloudflare, query the authoritative nameservers:

```bash
dig +tcp +norec @{{ns1}} {{host}} A
dig +tcp +norec @{{ns2}} {{host}} A
```

Check that the header contains the `aa` flag. A router can intercept UDP port 53
and answer from its cache in the name of the queried server; such an answer has
no `aa`. If TCP is not possible, repeat the query from a second network
(`PLS-DNS-006`).

A record may disappear from one nameserver slightly before the other. Verify both
are empty before declaring cleanup complete; a public resolver such as
`1.1.1.1` can keep a cached A record until TTL expiry.

## 8. Local orchestration and evidence

Use `wellmanifest/secrets` (Lockerless) to lease credentials into a process,
never into a command argument. Use `cotutorial` OQL probes or a DockURI/UriPortal
DAG for repeatable procedures. A conforming run records:

- the method and actor plane;
- the exact target and before state;
- the approval for a write/root step;
- the observed after state and verification;
- the cleanup/rollback result.

The run receipt is evidence of procedure and integrity, never an independent
approval or a certificate of production readiness.

## 9. Polish registrar control planes (`aftermarket.pl` and `premium.pl`)

Delegation changes (`NS`, glue hosts, `DNSSEC` / `DS` removal) happen at the
registrar while zone records stay in Plesk (and any connected DNS module such as
`cloudflaredns`).

| Registrar | Structured API | Web panel login | Domain list / NS / DNSSEC URLs |
| --- | --- | --- | --- |
| `aftermarket.pl` | Official JSON API (`https://json.aftermarket.pl/domain/list`, `/domain/list/count`, `/domain/dns/list`, `/domain/dnssec/list`) with HTTP Basic Auth (`public_key:secret_key`) when provisioned in `Account > List of API keys` | `form[action="/User/Login/"]` on `https://www.aftermarket.pl/` (`_csrf`, `login`, `password`); `/login/` may return HTTP 403 while the homepage still renders the login form | List: `/Domain/List/` (single page, includes Polish IDNs); NS: `/Domain/NS/?domain={{domain}}` (POST redirects `302` to `/Domain/NS2/?md5=...`); Records: `/Domain/DNS/List/?domain={{domain}}`; Glue: `/Domain/Host/List/?domain={{domain}}`; DNSSEC: `/Domain/DNSSEC/List/?domain={{domain}}`, `/Domain/DNSSEC/Enable/?domain={{domain}}` |
| `premium.pl` | No public JSON REST list endpoint observed at `https://api.premium.pl/` (returns HTML web UI); do not assume REST endpoints exist there | `https://premium.pl/account/login.html` (`#premiumpllogin`, `#premiumplpasswd`), supported by `cotutorial`'s `curllm_bridge.py` (`premium_access`) | List (DNS view): `/domain/list.html?blocked=0&hidden=0&viewtype=dns`; Glue: `/host/list.html`, `/host/add.html?name=ns1.{{domain}}` (POST `/host/add/add.html`); NS: `/domain/changens.html?name={{domain}}&type=domain` (POST `/domain/changens/change.html`) |

Credential delivery:

- Lease username and password in memory only via `lockerless exec --name {{entry}} --origin {{origin}} --fields username,password --prefix REG_ -- ...`; clear input values immediately after `requestSubmit()` and never log form data or cookies.
- When `cotutorial`'s active release venv lacks `curllm_core` or Playwright's downloaded Chromium binary is missing, check alternate installed venvs or attach Playwright to a local Twinerd Chrome CDP endpoint (`connect_over_cdp("http://127.0.0.1:{{cdp_port}}")`) / system Chrome binary (`executable_path="/opt/google/chrome/chrome"`).
- Always run the obstruction check before clicking submit buttons (for example, `aftermarket.pl` renders `#mjp_cookie`, which intercepts clicks until dismissed via `"Tylko niezbędne"`).

Subdomain auto-sync note (observed on Plesk Obsidian 18.0.83 with
`cloudflaredns`): creating a subdomain via `POST /api/v2/domains` with
`parent_domain.id` creates the `A {{sub}}.{{parent}}.` record and can sync it
automatically when the parent domain has `isSyncEnabled=true`. Always verify
both authoritative nameservers with the `aa` flag over TCP (`PLS-DNS-002`,
`PLS-DNS-006`).

# Plesk pitfalls and anti-patterns

These are observed failure modes, not hypothetical warnings. Each one includes
the safe alternative.

## Secrets

- **XML `site get` can return `ftp_password` in plaintext.** Redact property
  values whose names contain `password`, `passwd`, `secret`, `token` or `key`
  before any logging, redaction regex, or receipt. Prefer the narrow REST
  endpoint and treat broader reads as secret-bearing.
- **Plesk session ids and single-use login URLs are bearer secrets.** A session
  token created by `POST /server/session` is as sensitive as an admin password.
  Never return it in a DAG result, ticket, chat transcript or receipt.
- **The SSL It forgery token is a secret too.** It is short-lived but still
  grants POST authority while valid. Never log it.
- **Useless redaction is worse than none.** Pattern redaction can miss
  XML-nested properties and can false-positive on harmless names containing
  `key` (for example a vault entry name). Use typed secret references and
  verified redaction.
- **Leaked credentials must be rotated.** Rotating the password and storing the
  replacement in the vault is the minimum; deleting logs or local files does not
  make the old value safe.

## SSL It / Let's Encrypt

- **The direct `install` endpoint's `validate*` flags were not authoritative.**
  On Plesk 18 with SSL It 1.x, sending `validateWww`,
  `validateWebMail`, `validateMail` and `validateWildcard` as `"false"` or
  `"0"`, or omitting them, still produced an order containing `www`, mail/webmail
  and a wildcard. The ACME server rejected it with
  `urn:ietf:params:acme:error:malformed` and a "redundant with a wildcard domain"
  message.
- **`zoneWildcardConfig.zoneConfiguredForWildcardDnsChallenge: true`** on a
  Cloudflare-backed zone commonly causes the panel to preselect a wildcard. Do
  not disable the shared zone wildcard configuration to force a single-domain
  certificate; it affects other certificates.
- **Use the root CLI for exact SANs:**
  `plesk ext sslit --certificate -issue -domain {{host}} -secure-domain -challenge http`.
  The subscription exec API cannot run it. If no privileged channel exists,
  require an approved operator to use the panel UI and deselect unwanted SANs.
- **An HTTP 200 from the SSL It install endpoint is not success.** Inspect
  `actionMessages` and the ACME error detail; then verify the certificate over
  public HTTPS.
- **Wildcards need DNS-01.** An HTTP-01-only flow with a wildcard SAN cannot
  complete. Do not mix a wildcard with a preferred HTTP challenge without
  proving the DNS challenge path.
- **Respect CA rate limits.** Failed malformed orders do not issue certificates,
  but repeated issuance tests can still hit per-account or per-domain limits.
  Use a staging CA or a single controlled test.

## Plesk panel / browser

- **The panel is a single-page app and direct navigation can fail** with
  `ERR_NETWORK_CHANGED`. Prefer the authenticated HTTP request context for
  server-rendered HTML/JSON; retry the browser with a local IPv4 resolver map
  when a rendered page is unavoidable.
- **Forgery protection rejects requests without the token** with
  `Session token has expired`. Read the `forgery_protection_token` meta tag after
  the session is established. The token is accepted as a form field or the
  `X-Forgery-Protection-Token` header depending on the endpoint.
- **A panel API is not a public API.** Extension routes such as
  `/modules/sslit/index.php/index/install/` and the cloudflaredns `/api/domain/*`
  routes are implementation details; their field semantics can change between
  extension versions.
- **The Cloudflare extension credentials endpoint is not a provider API token.**
  It returns a boolean or an opaque value; do not build a DNS automation
  contract on it.

## API keys and auth

- **API key IP binding is evaluated against the source IP Plesk sees.** A public
  IP reported by an outbound checker can differ from the address seen by the
  panel (proxy, NAT, IPv6). Create the key with an explicit IP list and verify
  it before storing it.
- **The REST API has no list-keys operation.** `GET /auth/keys` returns 405. Use
  the XML API `secret_key get_info` or the panel UI to inventory keys; delete by
  key value or numeric id.
- **Unbound admin keys are high risk.** Prefer a bounded IP list, a clear
  description, and a vault entry. Revoke keys that are no longer used.
- **The subscription exec user is not root.** `plesk ext sslit`, `plesk bin
  secret_key` and other root utilities fail with "must run as root"; do not
  misclassify them as writable subscription steps.
- **Basic Auth and panel login are different planes.** Basic Auth can create
  REST keys and sessions; a panel login still needs the session URL and may
  require MFA unless the session was created with `skip_mfa`.

## DNS and external providers

- **Plesk DNS is not always the public authority.** The domain may be delegated
  to Cloudflare or another provider. The Plesk Cloudflare module syncs additions
  from the Plesk zone; a delete may not propagate when a domain is deleted.
- **A cached resolver is not evidence.** `1.1.1.1` or a local resolver can hold
  a stale A record after both authoritative nameservers are empty. Verify
  `@{{ns1}}` and `@{{ns2}}` (the actual delegated nameservers) separately.
- **Cleanup of an orphaned external record** may require adding the same record
  through the Plesk DNS zone, letting the module observe it, deleting it through
  Plesk, and waiting for both authoritative nameservers to become empty. This is
  a reconciliation, not a blind export of the whole zone.
- **Importing a whole external zone to "fix one record" is risky.** It can add
  or overwrite unrelated records. Prefer a single-record reconciliation behind an
  approval.
- **Module state is not the external zone.** `isSyncEnabled=true`,
  `isImported=true`, `lastOperationName=export` and a success status only describe
  the Plesk module. The Plesk zone can hold the new A value while the module
  reports export success and the authoritative nameservers still return the old
  address. A successful export can also add the intended address while leaving
  a stale duplicate, so compare the complete answer set, not the first value.
  Stop, keep the evidence, and retry through the module UI/sync. Do not edit
  Cloudflare directly unless the recorded direct-provider exception exists.
- **A rotating single answer is not proof of propagation.** If repeated queries
  to the same authoritative nameserver alternate between old and new, it can be
  short-lived anycast edge propagation, a split zone, a provider load balancer or
  an unmapped record. Compare complete answer sets and wait; if it persists, the
  Plesk module may not manage the object and repeated exports will not remove
  it. Escalate for an approved provider-side change.
- **Adding the same value does not adopt an older external record.** A record
  that predates the module mapping gets a new `CFIdentifier` when re-added
  through Plesk; deleting it removes only the new mapping. The original answer
  survives. Compare identifiers, do not loop add/delete (`PLS-DNS-004`), and
  escalate for an approved provider-side deletion or a controlled import with a
  full before-state.
- **Changing a record type is not atomic.** Replacing a `CNAME` with an `A` in
  Plesk can leave the old `CNAME` in the provider while the new `A` exists only
  in Plesk. Query both types (`dig CNAME`, `dig A`); a surviving CNAME shadows
  the A and is another `PLS-DNS-004` case, not a successful type change.
- **An old answer can come from your own router.** Some routers answer every UDP
  DNS query from a cache, even one addressed to an authoritative server. The sign
  is a missing `aa` flag, and a different result over TCP or from another
  network. Check this before you blame the provider (`PLS-DNS-006`).
- **DNSSEC makes a name server change dangerous.** While the registry or a
  resolver cache holds the old `DS`, validating resolvers reject the new zone.
  Remove `DS`, wait out its TTL and only then change the servers (`PLS-DNS-005`).
- **A registrar is not automatically the DNS authority.** A registrar can hold
  the registration while another provider serves the zone. `dig NS {{domain}} +short`
  first; editing registrar-hosted records does not change a delegated zone.
- **HTTP-01 before a DNS cutover cannot succeed.** If the public A still points
  at the old server, the ACME challenge is answered there, not on Plesk. Either
  cut over first or use DNS-01 through the approved integration. An origin-only
  `curl --resolve` proves the site, not the public challenge path.

## Releases and files

- **Do not patch an active release.** Adding files to a release after staging
  breaks `.staged-sha256` unless the manifest is regenerated; regeneration makes
  the deployed tree diverge from the reviewed bundle. Build and stage a new
  release instead.
- **Hardlink copies and directory ownership matter.** A subscription-user copy
  can change directory groups. The web server needs traverse permission on every
  directory and read permission on files. `cp -al` preserves file inodes; set
  directory modes deliberately and verify with a public request.
- **Do not use a shared docroot for a temporary domain** unless deletion is
  proven not to remove the shared tree. Prefer a dedicated temporary docroot.
- **Release verification must compare the staged manifest**, not only check the
  current symlink. A symlink without a matching `.staged-sha256` is not a
  verified release.
- **A new subscription can have `/bin/false` and mail enabled by default.** The
  exec API then fails with "SSH access is forbidden with /bin/false shell" even
  for a harmless command. This is not a transient error. Use the admin fs API
  (mkdir parent-first, upload base64, chmod) and a direct release docroot, or
  request a login shell as a separate approved change. Disable unused mail
  explicitly.

## Cleanup and evidence

- **Temporary domains and DNS records are production state.** Track the domain
  id, docroot and DNS record from the start; put cleanup in a `finally` block
  and verify it.
- **A successful cleanup is not proven by one query.** Check domain absence,
  Plesk DNS record absence, both authoritative nameservers and the temporary
  docroot.
- **A receipt proves integrity and procedure, not approval or production
  readiness.** Keep approvals, observed checks and rollback evidence separate.

## SSH

- **SSH is not the default Plesk control plane.** Use REST/XML/CLI/UI methods
  first. When SSH is unavoidable, require explicit authorization, record the
  reason and the command, and keep root actions auditable.

## Nginx, Apache reconfiguration and CSP

- **Never put `location /` inside `vhost_nginx.conf` when nginx proxy mode is
  enabled (`PLS-NGINX-001`).** Plesk's generated `nginx.conf` already declares
  `location /` when `nginxProxyMode=true`. Adding another `location /` fails
  `nginx -t` with `duplicate location "/"`, aborts `httpdmng` /
  `plesk repair web` across unrelated domains, and accumulates failed rows in
  `psa.Configurations`. Use `location ~ ^/` (or a narrow prefix) or disable
  nginx proxy mode explicitly.
- **Never silence `plesk repair web` or `httpdmng` errors (`PLS-NGINX-003`).**
  Trailing `>/dev/null 2>&1 || true` hides broken `vhost_nginx.conf` includes
  while `psa.Configurations` fills with `status='error'` entries. Worse, if
  `apache2` reloads while Plesk is still regenerating `server.conf` /
  `zz010_psa_httpd.conf` and `httpdmng` subsequently aborts, Apache can run
  without `Options SymLinksIfOwnerMatch` (`AH00670: Options FollowSymLinks and
  SymLinksIfOwnerMatch are both off`) causing a server-wide `403 Forbidden`
  outage. Always run `apache2ctl -t`, `nginx -t` (or `nginx-config -t`), check
  `psa.Configurations` (`status='error'` == `0`), and reload both `apache2` and
  `nginx`.
- **Never strip existing `add_header Content-Security-Policy` lines with a
  `[^;]*;` regex (`PLS-NGINX-004`).** Because CSP header values contain `;`
  between directives inside quotes, regexes like `[^;]*;` fail to remove prior
  rules cleanly and leave duplicate `Content-Security-Policy` headers. Browsers
  enforce the *intersection* of multiple CSP headers, silently breaking apps.
  Perform line-based idempotent replacement and assert a single CSP header via
  `curl -sIL`.
- **Never apply blanket `connect-src 'self'` or `script-src 'self'` without
  inventorying application origins (`PLS-NGINX-004`).** SPAs calling cross-origin
  APIs (`api.*`) or pages loading external CDN scripts, stylesheets, or fonts
  break immediately under `'self'`-only rules. Enumerate required origins first
  and verify zero CSP/console errors in headless Chromium.

## Filesystem permissions, users, and nginx ULIMIT

- **Using `rsync -a`/`-o`/`-g`/`-p` as root or across dev UIDs breaks vhost
  ownership (`PLS-FS-001`).** Local developer accounts or CI containers map
  files to `dev:dev` or `root:root` / `0755`, overwriting Plesk's required
  `<sub_user>:psaserv` `0750` on `httpdocs/` and `<sub_user>:psacln`
  `0755`/`0644` inside, which triggers `plesk repair fs` `[ERROR]` and Apache
  traversal failures. Always use subscription-user API upload or `rsync -rlzt
  --no-owner --no-group --no-perms --omit-dir-times`.
- **Docker `www-data` UIDs, `chmod 777`/`666`, or container bind-mounts inside
  `/var/www/vhosts/` trigger security-breach warnings (`PLS-FS-002`).**
  World-writable files (`o+w`) or files neither readable nor writable by the
  vhost owner inside `/var/www/vhosts/<domain>/` are flagged as potential
  compromises (`[INFO]`/`[ERROR]` in `plesk repair fs`). Isolate Docker state
  in `/opt/<service>` or named volumes behind Plesk reverse proxy.
- **Direct `LLM + ssh` as `root@` bypasses change review and expands blast
  radius (`PLS-SSH-001`).** An unreviewed shell session running `plesk repair
  web`, `chmod`, or `rsync` as `root` can impact 100+ hosted domains at once.
  Route operations through `LLM + cotutorial` (`--contract`,
  `OperationLease`, TellMesh approval) and hardened SSH (`PLS-SSH-002`).
- **Hosting >=100 domains exhausts default nginx `LimitNOFILE=1024`
  (`PLS-NGINX-005`).** When `plesk repair` warns about nginx `ULIMIT`
  (KB 213938485), raise systemd `LimitNOFILE` and `worker_rlimit_nofile`
  explicitly before socket/file-descriptor exhaustion hits live sites.

## Automated Probes, ModSecurity, and Fail2Ban Self-Bans

- **Never fan out dotfile/sensitive-path probes per hostname across 100+ domains
  on one origin IP (`PLS-WAF-001`).** Throttling by hostname instead of resolved
  origin IP multiplies traffic across shared Plesk servers and triggers
  `plesk-modsecurity` + `fail2ban`, banning your workstation across ports `22`,
  `80`, `443`, and `8443` (`Connection refused`). Resolve the shared origin IP
  in `HostRateLimiter` (`<= 1.0 QPS`), trip an `OriginCircuitBreaker` after 2x
  `Connection refused` or repeated HTTP `403`/`429`, and recover cleanly via
  `fixplesk rescue triage` + `fixplesk rescue unban` in KVM.

## Polish registrars (`aftermarket.pl`, `premium.pl`) and browser automation

- **Newly registered `aftermarket.pl` domains can enable DNSSEC by default.**
  Observed 2026-12: freshly registered domains carried two `DS` records with TTL
  `86400` at `a-dns.pl`. Changing NS before disabling DNSSEC and waiting out
  the `DS` TTL breaks validating resolvers (`PLS-DNS-005`). Always query `DS` at
  `a-dns.pl` and `f-dns.pl` before choosing or delegating a domain.
- **The `#mjp_cookie` banner on `aftermarket.pl` intercepts form clicks.**
  Even after `scrollIntoView({block: "center"})`, `#mjp_cookie` can cover
  `button[type="submit"]` on `/Domain/NS/?domain=...` while its root wrapper
  reports non-visible to naive checks. Dismiss it via its `"Tylko niezbędne"`
  button and confirm `elementFromPoint` hits the submit button before creating
  the attempt marker or clicking.
- **`aftermarket.pl` login path quirks.** `GET /login/` can return HTTP `403`
  (`ERR_HTTP_RESPONSE_CODE_FAILURE`), and the homepage itself can return HTTP
  `403` while still rendering HTML containing `form[action="/User/Login/"]`.
  The first `"Logowanie"` link in the DOM may be a hidden mobile button; prefer
  submitting the visible modal/login form cleanly with `_csrf` preserved.
- **Do not assume `https://api.premium.pl/` is a JSON REST API.** Observed
  2026-12: it returned the standard HTML web application, and
  `/account/api.html` returned an empty page title. Use the documented
  Playwright/Lockerless panel flow (see `R15` and `cotutorial`
  `curllm_bridge.py`).
- **`GET /api/v2/domains/{subdomain_id}/mail` can return HTTP 500 on Plesk
  Obsidian 18.0.83.** Observed on a newly created virtual subdomain while the
  parent domain's `/mail` endpoint returned HTTP `200`. Treat this as a
  subdomain API limitation rather than a broken site.
- **Release venvs may omit `curllm_core` or Playwright browser downloads.**
  When `cotutorial` switches to a release venv lacking `curllm_core` or when
  `chromium_headless_shell` is not installed under `~/.cache/ms-playwright`, do
  not fall back to plain-text passwords in CLI arguments. Reuse an installed
  Playwright venv with system Chrome (`executable_path="/opt/google/chrome/chrome"`)
  or an existing loopback Twinerd Chrome CDP port, keeping credentials inside
  `lockerless exec` memory.

---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "plesk-ssh-last-resort",
  "kind": "information",
  "version": 1,
  "title": "Plesk SSH as a last resort",
  "status": "draft",
  "owner": "wellmanifest/plesk",
  "scope": "repository",
  "created": "2026-12-12",
  "updated": "2026-12-12",
  "review_after": "2027-06-12",
  "source_revision": "0.1.2",
  "affected_repositories": ["wellmanifest/plesk"],
  "evidence": ["docs/METHODS.md", "docs/PITFALLS.md", "policy.json"]
}
---

# Information: Plesk SSH as a last resort

<!-- docs:section purpose -->
## Purpose

Define the only approved way to use SSH for a Plesk task, so an LLM does not
turn a root-only edge case into an unreviewed shell habit.

<!-- docs:section scope -->
## Scope

Root CLI actions that have no API or panel path, for example exact-SAN
`plesk ext sslit` issuance. Routine domains, DNS, files, releases and status
reads use REST, XML or the panel session instead.

<!-- docs:section evidence -->
## Evidence

Method selection: [`../METHODS.md`](../METHODS.md). Observed constraints:
[`../PITFALLS.md`](../PITFALLS.md). Rule: `PLS-016` in
[`../../policy.json`](../../policy.json).

<!-- docs:section content -->
## Content

### Preconditions

1. A named operator has approved the exact root command and target.
2. The host key is pinned; key-only auth is used; agent forwarding and password
   prompts are disabled.
3. The command has a bounded target and a rollback/cleanup path.
4. No secret appears in the command line, shell history or log.
5. The operation is recorded in the ticket/operation envelope.

### Example: exact-SAN TLS

```bash
ssh -o BatchMode=yes -o IdentitiesOnly=yes {{root_host}} \
  'plesk ext sslit --certificate -issue -domain {{host}} -secure-domain -challenge http'
```

- This is a root command. Do not run it through the subscription exec API.
- Capture only the exit status and a sanitized result, then verify from outside:
  ```bash
  openssl s_client -servername {{host}} -connect {{host}}:443 </dev/null \
    | openssl x509 -noout -subject -issuer -dates -ext subjectAltName
  curl --fail --silent --show-error https://{{host}}/
  ```
- If the command fails, return to
  [the TLS analysis](../ANALYSIS/PLESK_TLS_CERTIFICATE_LIFECYCLE.md) and the
  matching error runbook before retrying.

### Do not

- Do not use SSH for a domain, DNS, file or release operation that REST can do.
- Do not use password auth, `StrictHostKeyChecking=no`, `sshpass`, or a key
  copied through chat.
- Do not run an unbounded shell pipeline; keep one approved command and its
  arguments.
- Do not treat a successful SSH exit as production verification.

<!-- docs:section limitations -->
## Limitations

- Root SSH is a privileged channel; this standard does not grant it.
- Host-specific shell paths and Plesk versions may differ.
- A root action can affect shared services; require a change window.

<!-- docs:section next_actions -->
## Next actions

- Use the project manifest to confirm the host and root boundary.
- Attach the sanitized command and external verification to the operation
  evidence.

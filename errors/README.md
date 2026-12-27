# Error Catalog (PLS)

Governed `wellmanifest/logs` catalog for the Plesk operations standard.

- Contract: `wellmanifest.logs/contract/v0.5`
  (`72e16ac823359879e01722e1e3e7017f50524c8cdf54e8eaec9d8802bc804e36`)
- Catalog: [`catalog.v1.json`](catalog.v1.json)

| Code | Severity | Category | Runbook |
| --- | --- | --- | --- |
| `PLS-AUTH-001` | `ERROR` | `AUTH` | [`runbooks/PLS-AUTH-001.md`](runbooks/PLS-AUTH-001.md) |
| `PLS-TLS-001` | `CRITICAL` | `SECURITY` | [`runbooks/PLS-TLS-001.md`](runbooks/PLS-TLS-001.md) |
| `PLS-TLS-002` | `ERROR` | `RUNTIME` | [`runbooks/PLS-TLS-002.md`](runbooks/PLS-TLS-002.md) |
| `PLS-DNS-001` | `ERROR` | `RUNTIME` | [`runbooks/PLS-DNS-001.md`](runbooks/PLS-DNS-001.md) |
| `PLS-UI-001` | `ERROR` | `AUTH` | [`runbooks/PLS-UI-001.md`](runbooks/PLS-UI-001.md) |
| `PLS-REL-001` | `ERROR` | `RUNTIME` | [`runbooks/PLS-REL-001.md`](runbooks/PLS-REL-001.md) |
| `PLS-SEC-001` | `CRITICAL` | `SECURITY` | [`runbooks/PLS-SEC-001.md`](runbooks/PLS-SEC-001.md) |
| `PLS-DOMAIN-001` | `ERROR` | `CONTRACT` | [`runbooks/PLS-DOMAIN-001.md`](runbooks/PLS-DOMAIN-001.md) |
| `PLS-DNS-002` | `ERROR` | `RUNTIME` | [`runbooks/PLS-DNS-002.md`](runbooks/PLS-DNS-002.md) |
| `PLS-DNS-003` | `ERROR` | `CONTRACT` | [`runbooks/PLS-DNS-003.md`](runbooks/PLS-DNS-003.md) |
| `PLS-TLS-003` | `ERROR` | `RUNTIME` | [`runbooks/PLS-TLS-003.md`](runbooks/PLS-TLS-003.md) |
| `PLS-DOMAIN-002` | `ERROR` | `CONTRACT` | [`runbooks/PLS-DOMAIN-002.md`](runbooks/PLS-DOMAIN-002.md) |
| `PLS-DNS-004` | `ERROR` | `RUNTIME` | [`runbooks/PLS-DNS-004.md`](runbooks/PLS-DNS-004.md) |
| `PLS-DNS-005` | `CRITICAL` | `RUNTIME` | [`runbooks/PLS-DNS-005.md`](runbooks/PLS-DNS-005.md) |
| `PLS-DNS-006` | `WARNING` | `RUNTIME` | [`runbooks/PLS-DNS-006.md`](runbooks/PLS-DNS-006.md) |
| `PLS-WAF-001` | `ERROR` | `RUNTIME` | [`runbooks/PLS-WAF-001.md`](runbooks/PLS-WAF-001.md) |

A runbook is a safe resolution path, not an approval. Revoke leaked credentials,
preserve evidence, and verify with an independent probe.

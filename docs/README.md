# Documentation — wellmanifest/plesk

## Core pages

- [Overview](../README.md) — normative standard, scope, invariants and method
  selection.
- [METHODS.md](METHODS.md) — REST v2, XML API, CLI, panel UI/session, file/exec
  and extension APIs, with privileges and request shapes.
- [RECIPES.md](RECIPES.md) — copy-ready operational procedures for domains, DNS,
  exact-SAN TLS, releases, credential rotation and cleanup.
- [PITFALLS.md](PITFALLS.md) — observed failure modes and anti-patterns.
- [SECURITY.md](SECURITY.md) — secret planes, vault-only values, redaction,
  least privilege and incident response.
- [CONFORMANCE.md](CONFORMANCE.md) — the checklist an operation must satisfy.
- [OPERATIONS.md](OPERATIONS.md) — DSL help page for the operation vocabulary.

## Task-oriented pages

- [Plesk operations guide for LLMs](SERVICE/PLESK_OPERATIONS_LLM_GUIDE.md).
- [TLS certificate lifecycle](ANALYSIS/PLESK_TLS_CERTIFICATE_LIFECYCLE.md).
- [Plesk extensions and modules](INFORMATION/PLESK_EXTENSIONS_AND_MODULES.md).
- [Project deployment manifest](INFORMATION/PLESK_PROJECT_DEPLOYMENT_MANIFEST.md).
- [Cotutorial and UriTask](INFORMATION/PLESK_COTUTORIAL_AND_URITASK.md).
- [Operations DSL and registry](INFORMATION/PLESK_OPERATIONS_DSL.md).
- [Operation evidence and reports](INFORMATION/PLESK_REPORT_EVIDENCE.md).
- [SSH as a last resort](INFORMATION/PLESK_SSH_LAST_RESORT.md).
- [Errors and runbooks](../errors/README.md).

## Machine-readable artifacts

- [Policy rules](../policy.json) — `PLS-001`…`PLS-021`.
- [Operation envelope schema](../schemas/plesk-operation.v1.json).
- [Project manifest schema](../schemas/plesk-project.v1.json).
- [DSL manifest](../dsl-manifest.json) and
  [operation registry example](../dsl/plesk-operations.example.json).
- [Extension inventory](../inventory/extensions.json).
- [Operation evidence example](../templates/operation-evidence.example.json).
- [Cotutorial examples](../examples/cotutorial/README.md).
- [Synthetic project example](../examples/projects/README.md) and
  [`tools/check_projects.py`](../tools/check_projects.py).

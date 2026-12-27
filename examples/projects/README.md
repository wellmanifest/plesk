# Project manifest examples

`example.plesk-project.yaml` is a synthetic project manifest for the schema in
[`../../docs/INFORMATION/PLESK_PROJECT_DEPLOYMENT_MANIFEST.md`](../../docs/INFORMATION/PLESK_PROJECT_DEPLOYMENT_MANIFEST.md).
It uses only reserved example names and contains no live host, credential or
subscription data.

Real adopter manifests are operational records. Keep them in the owning
project's private recovery or deployment directory; do not publish hostnames,
system users, docroots or vault entry names in this standard.

Validate the synthetic example offline:

```bash
python3 tools/check_projects.py --offline
```

To probe a real project read-only, point the tool at the private manifest
directory and provide the Plesk origin. The origin can be resolved from the
manifest's `host`, or passed explicitly:

```bash
python3 tools/check_projects.py \
  --projects /path/to/private/project-manifests \
  --origin-host plesk.example.com
```

The live probe verifies that each project host resolves on the authoritative
nameservers to the Plesk origin (or a documented proxy address), and that
HTTPS/TLS has a host SAN, a valid expiry and an HTTP 200 response.

Manifests contain only vault entry names, never credential values. Update them
when a project changes its host, subscription user, PHP handler, release layout
or DNS authority.

The check script requires `pyyaml`, `jsonschema` and `dig`; no Plesk API key is
needed for the public probe.

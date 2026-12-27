#!/usr/bin/env python3
"""Validate Plesk project manifests and probe their public state.

Read-only. No Plesk API key and no secret are required.
Requires: pyyaml, jsonschema, dig (bind-utils), python3.
"""
from __future__ import annotations

import argparse
import json
import socket
import ssl
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

import jsonschema
import yaml

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = ROOT / "schemas" / "plesk-project.v1.json"
INVENTORY = ROOT / "inventory" / "extensions.json"
PROJECTS = ROOT / "examples" / "projects"
TIMEOUT = 20


def dig(args: list[str]) -> list[str]:
    try:
        out = subprocess.run(["dig", "+short", *args], capture_output=True, text=True, timeout=TIMEOUT, check=False).stdout
        return [line.strip() for line in out.splitlines() if line.strip()]
    except Exception:
        return []


def dns_check(manifest: dict, host: str, origin_ip: str) -> dict:
    zone = manifest["subscription"]["domain"]
    nameservers = dig(["NS", zone])
    nameservers = [ns.rstrip(".") for ns in nameservers]
    if not nameservers:
        answers = dig([host, "A"])
        return {"ok": origin_ip in answers, "mode": "resolver", "answers": answers}
    per_ns = {ns: dig(["@" + ns, host, "A"]) for ns in nameservers}
    values = [ip for ips in per_ns.values() for ip in ips]
    origin = origin_ip in values
    proxied = not origin and any(ip.startswith(("104.", "172.67.", "188.114.")) for ip in values)
    return {
        "ok": origin or proxied,
        "mode": "authoritative",
        "origin": origin,
        "proxied": proxied,
        "answers": per_ns,
    }


def https_check(host: str) -> dict:
    try:
        context = ssl.create_default_context()
        with socket.create_connection((host, 443), timeout=TIMEOUT) as raw:
            with context.wrap_socket(raw, server_hostname=host) as tls:
                cert = tls.getpeercert()
        san = [v for k, v in cert.get("subjectAltName", ()) if k == "DNS"]
        issuer = {k: v for item in cert.get("issuer", ()) for k, v in item}
        not_after = cert.get("notAfter", "")
        remaining = (ssl.cert_time_to_seconds(not_after) - time.time()) / 86400 if not_after else -1
        request = urllib.request.Request(f"https://{host}/", headers={"User-Agent": "wellmanifest-plesk-check/1.0"})
        with urllib.request.urlopen(request, timeout=TIMEOUT, context=context) as response:
            headers = {k.lower(): v for k, v in response.headers.items()}
            return {
                "ok": response.status == 200 and host in san and remaining >= 14,
                "http": response.status,
                "san": san,
                "issuer": issuer.get("commonName"),
                "days": round(remaining, 1),
                "csp": bool(headers.get("content-security-policy")),
                "hsts": bool(headers.get("strict-transport-security")),
            }
    except Exception as exc:
        return {"ok": False, "error": type(exc).__name__}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--offline", action="store_true")
    parser.add_argument("--only", default="")
    parser.add_argument("--projects", type=Path, default=PROJECTS, help="Directory containing *.plesk-project.yaml (private fixtures are not shipped)")
    parser.add_argument("--origin-host", default="", help="Plesk host used to resolve the origin IP for live probes")
    parser.add_argument("--origin-ip", default="", help="Plesk origin IP for live probes")
    args = parser.parse_args()
    projects_dir = args.projects.expanduser().resolve()
    if not projects_dir.is_dir():
        print(f"projects directory not found: {projects_dir}", file=sys.stderr)
        return 2
    schema = json.loads(SCHEMA.read_text())
    inventory = json.loads(INVENTORY.read_text())
    active = {x["id"]: x for x in inventory.get("extensions", []) if x.get("active")}
    results = []
    failures = 0
    for path in sorted(projects_dir.glob("*.plesk-project.yaml")):
        if args.only and args.only not in path.name:
            continue
        manifest = yaml.safe_load(path.read_text())
        try:
            jsonschema.validate(manifest, schema)
            schema_ok = True
        except Exception as exc:
            schema_ok = False
            failures += 1
            results.append({"project": path.stem, "kind": "schema", "ok": False, "detail": str(exc)[:300]})
        if not schema_ok:
            continue
        for ext in manifest.get("extensions", {}).get("required", []):
            ok = ext in active
            if not ok:
                failures += 1
            results.append({"project": path.stem, "kind": "extension", "target": ext, "ok": ok})
        if args.offline:
            continue
        if manifest.get("host") == "plesk.example.com":
            results.append({"project": path.stem, "kind": "skip", "ok": True, "detail": "synthetic example"})
            continue
        origin_host = args.origin_host or manifest.get("host", "")
        origin_ip = args.origin_ip or ((dig([origin_host, "A"]) or [""])[0] if origin_host else "")
        if not origin_ip:
            failures += 1
            results.append({"project": path.stem, "kind": "origin", "ok": False, "detail": "no origin IP; pass --origin-host or --origin-ip"})
            continue
        for domain in manifest.get("domains", []):
            host = domain["host"]
            dns = dns_check(manifest, host, origin_ip)
            https = https_check(host)
            if not dns.get("ok") or not https.get("ok"):
                failures += 1
            results.append(
                {
                    "project": path.stem,
                    "kind": "domain",
                    "target": host,
                    "ok": bool(dns.get("ok") and https.get("ok")),
                    "dns": dns,
                    "https": https,
                }
            )
    for item in results:
        status = "PASS" if item.get("ok") else "FAIL"
        target = item.get("target") or item.get("kind")
        detail = ""
        if item.get("kind") == "domain":
            d = item["dns"]
            h = item["https"]
            detail = f"dns={d.get('mode')}/{d.get('origin') or d.get('proxied')} https={h.get('http')} san={h.get('san')} issuer={h.get('issuer')} days={h.get('days')} csp={h.get('csp')} hsts={h.get('hsts')}"
        elif item.get("kind") == "extension":
            detail = "installed+active" if item.get("ok") else "missing/inactive"
        elif item.get("detail"):
            detail = item["detail"]
        print(f"{status:4} {item['project']:12} {target:26} {detail}")
    print(json.dumps({"projects": len(list(projects_dir.glob("*.plesk-project.yaml"))), "checks": len(results), "failures": failures}, indent=2))
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Read-only TLS probe used by the Cotutorial example."""
import json
import socket
import ssl
import sys

host = sys.argv[1]
context = ssl.create_default_context()
with socket.create_connection((host, 443), timeout=20) as raw:
    with context.wrap_socket(raw, server_hostname=host) as tls:
        cert = tls.getpeercert()
subject = {k: v for item in cert.get("subject", ()) for k, v in item}
issuer = {k: v for item in cert.get("issuer", ()) for k, v in item}
print(
    json.dumps(
        {
            "host": host,
            "subject_cn": subject.get("commonName"),
            "issuer_cn": issuer.get("commonName"),
            "not_after": cert.get("notAfter"),
            "san": [v for k, v in cert.get("subjectAltName", ()) if k == "DNS"],
        },
        indent=2,
    )
)

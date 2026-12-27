#!/usr/bin/env python3
"""Read-only Plesk REST probe used by the Cotutorial example.

Environment:
  PLESK_BASE  e.g. https://plesk.example.com:8443/api/v2
  PLESK_KEY   leased by Lockerless; never passed as an argument
"""
import json
import os
import sys
import urllib.error
import urllib.request

base = (sys.argv[2] if len(sys.argv) > 2 else os.environ.get("PLESK_BASE", "https://plesk.example.com:8443/api/v2")).rstrip("/")
key = os.environ["PLESK_KEY"]
path = sys.argv[1] if len(sys.argv) > 1 else "/server"
request = urllib.request.Request(base + path, headers={"X-API-Key": key, "Accept": "application/json"})
try:
    with urllib.request.urlopen(request, timeout=30) as response:
        body = response.read().decode("utf-8", "replace")
        print(f"HTTP {response.status}")
        print(body[:4000])
        sys.exit(0)
except urllib.error.HTTPError as exc:
    print(f"HTTP {exc.code}")
    print(exc.read().decode("utf-8", "replace")[:2000])
    sys.exit(1)

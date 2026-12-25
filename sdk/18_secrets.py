"""Use an API token saved in the portal without ever seeing its value.

Usage: python sdk/18_secrets.py MY_TOKEN      (a name from the portal → Secrets)

The value goes straight into the sandbox as $MY_TOKEN; in output you read back it is replaced by
[secret MY_TOKEN]. A new secret has to be allowed for your API key in the portal first."""
import sys

from _env import check_env
from wbxsandbox import Sandbox, list_secrets

check_env()

print("your secrets (names only):", ", ".join(s["name"] for s in list_secrets()) or "none")
if len(sys.argv) != 2:
    raise SystemExit("Pass one of the names to use it in a sandbox.")

name = sys.argv[1]
with Sandbox.create(timeout=120, internet=False, secrets=[name]) as sb:
    print("length inside the sandbox:", sb.run(f'printf %s "${name}" | wc -c', timeout=5).check().stdout.strip())
    print("what you can read back:", sb.run(f'echo "${name}"', timeout=5).check().stdout.strip())

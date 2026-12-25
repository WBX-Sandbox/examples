"""Publish an app at a permanent public address – https://<name>.box.wbxbox.net, no token.

Usage: python sdk/16_published_app.py <name>      (3–40 lowercase letters, digits and hyphens)

The sandbox sleeps without visitors and wakes up on the next visit. Needs a paid plan or at least
US$15 of top-ups in total; apps above the number included in your plan have a small monthly price:
https://sandbox.wbx.cz/docs/sandboxes/apps"""
import sys

from _env import check_env
from wbxsandbox import Sandbox, features

check_env()

if len(sys.argv) != 2:
    raise SystemExit(__doc__)
if not features().get("apps"):
    raise SystemExit("Published apps need a paid plan or at least US$15 of top-ups in total.")

name = sys.argv[1]
sb = Sandbox.create(name=f"app-{name}", timeout=600, on_timeout="pause", internet=False)
try:
    sb.files.write("/home/user/site/index.html", "<!doctype html><title>Hello</title><h1>Hello from a published app</h1>")
    # start_command starts the app again whenever nothing listens on the port, so there is no need to start it here
    app = sb.publish(name, 8000, start_command="python3 -m http.server 8000 --bind 0.0.0.0", cwd="/home/user/site")
    print("public address (anyone can open it):", app.url)
    try:
        input("Press Enter to unpublish the app and destroy the sandbox... ")
    finally:
        app.unpublish()
finally:
    sb.kill()

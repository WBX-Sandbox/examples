"""Prepare an environment once, then start several sandboxes from it: disk snapshot and clones."""
from _env import check_env
from wbxsandbox import Sandbox

check_env()

with Sandbox.create(timeout=600, allow=["pypi.org", "files.pythonhosted.org"]) as sb:
    sb.run("pip install -q --root-user-action=ignore humanize", timeout=120).check()

    # a snapshot is the disk: installed packages and files, not memory
    snap = sb.snapshot(name="sdk-example-setup")
    print("snapshot:", snap.id, f"{snap.size_bytes / 1e6:.0f} MB")
    try:
        with Sandbox.create(from_snapshot=snap.id, timeout=120, internet=False) as fresh:
            print("new sandbox from it:", fresh.run("python3 -c 'import humanize; print(humanize.intcomma(1234567))'").check().stdout.strip())
    finally:
        snap.delete()                       # a snapshot is billed as storage until you delete it

    # clone = snapshot + new sandboxes in one call; each copy is billed and counts towards your limits
    copies = sb.clone(count=2, timeout=120)
    try:
        for i, copy in enumerate(copies, 1):
            print(f"clone {i}:", copy.run(f"python3 -c 'import humanize; print(humanize.ordinal({i}))'").check().stdout.strip())
        for err in copies.errors:           # e.g. over your plan's number of concurrent sandboxes
            print("not created:", err["error"])
    finally:
        for copy in copies:
            copy.kill()

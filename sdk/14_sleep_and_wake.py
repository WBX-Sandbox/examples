"""A named sandbox that falls asleep and wakes up with its files and running programs.

Asleep it uses no compute (its disk is billed as storage). The same name returns the same sandbox,
also in a later run – this is how an agent gets a workspace that remembers."""
from _env import check_env
from wbxsandbox import Sandbox

check_env()

NAME = "sdk-example-workspace"

# falls asleep after 10 minutes without requests or at the end of its lifetime, instead of being destroyed
sb = Sandbox.create(name=NAME, timeout=600, on_timeout="pause", idle_timeout=600, internet=False)
try:
    sb.files.write("/home/user/notes.txt", "remember me")
    sb.run("nohup sh -c 'i=0; while true; do i=$((i+1)); echo $i > /tmp/counter; sleep 1; done' >/dev/null 2>&1 &", timeout=5)

    sb.sleep()                              # or just stop using it
    print("asleep:", sb.id)

    same = Sandbox.create(name=NAME)        # wakes it up in a few seconds
    print("same sandbox:", same.id == sb.id)
    print("file:", same.files.read_text("/home/user/notes.txt"))
    before = same.run("cat /tmp/counter", timeout=5).stdout.strip()
    after = same.run("sleep 3; cat /tmp/counter", timeout=10).stdout.strip()
    print("background process still counting:", before, "->", after)
finally:
    sb.kill()                               # leave this out to keep the workspace
    print("sandbox destroyed")

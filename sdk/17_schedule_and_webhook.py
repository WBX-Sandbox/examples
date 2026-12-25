"""Save a job that runs by itself – on a schedule, when a webhook URL is called, or both.

Needs a paid plan or at least US$15 of top-ups in total. Only the runs are billed, like any other job."""
import os

from _env import check_env
from wbxsandbox import Trigger, features, get_budget, get_job

check_env()

if not features().get("triggers"):
    raise SystemExit("Schedules and webhooks need a paid plan or at least US$15 of top-ups in total.")

# price limit of one run, in your account's billing currency
currency = get_budget()["currency"]
max_cost = os.environ.get("WBX_MAX_COST", "").strip() or ("2.50" if currency == "CZK" else "0.10")

# $WBX_TRIGGER_EVENT is schedule, webhook or manual; values of environment variables are masked in job logs,
# so the command compares it instead of printing it
COMMAND = 'if [ "$WBX_TRIGGER_EVENT" = manual ]; then echo "report: started by hand"; else echo "report: started by itself"; fi'

t = Trigger.create("sdk-example-report", COMMAND, timeout_seconds=60, internet=False,
                   schedule="0 7 * * 1-5", timezone="Europe/Prague",   # weekdays at 7:00
                   webhook=True, max_cost=max_cost)
try:
    print("next runs:", ", ".join(t.next_runs[:3]))
    print("webhook URL created:", bool(t.webhook_url), "(t.webhook_url is shown only now – store it like a password)")

    run = t.run()                            # one run now, to try it
    job = get_job(run["job_id"]).wait(timeout=300)
    print("job:", job.status, "|", job.log_text().strip())
finally:
    t.delete()                               # leave this out to keep the schedule
    print("trigger deleted")

# WBX Sandbox – examples

**Give your AI agent its own computer.** [WBX Sandbox](https://sandbox.wbx.cz) runs code in isolated Linux microVMs (Firecracker) that start from a memory snapshot, have their own kernel, disk and network rules, and disappear when the work is done – or fall asleep with their files for later. Connect it to Claude, ChatGPT or any MCP client, or drive it from Python, TypeScript or the REST API.

This repository has two kinds of examples:

- **[Use cases](#use-cases)** – complete tasks you can run as they are, each mirroring something an agent typically does.
- **[SDK basics](#sdk-basics)** – one small script per feature of the Python SDK.

Servers run in the EU. Start free, no card required: **https://sandbox.wbx.cz**

---

## Connect your assistant in a minute

MCP server: `https://sandbox.wbx.cz/mcp`

| Client | How |
|---|---|
| **Claude** (web, desktop) | Customize → Connectors → *Browse connectors* → search for “WBX” → *Connect* → sign in and *Allow access*. In a chat: **+** → Connectors → turn on WBX Sandbox. |
| **ChatGPT** | Search for “WBX” under Apps → *Connect* → sign in and *Allow access*. In a new chat pick WBX Sandbox from the **+** menu. |
| **Claude Code, Cursor, VS Code, Codex CLI, Gemini CLI** | `npx @wbx-sandbox/connect` finds the tools on your computer, shows what it will change and asks first. |
| **Other MCP clients** | See [mcp/](mcp/) for adding the server by hand, API-key and stdio setups. |

Menus differ a little between versions; the current steps with pictures are on [Connect your AI assistant](https://sandbox.wbx.cz/docs/connect).

Then just ask, for example:

> Download https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_2026-06.parquet into a WBX sandbox, keep the data out of this chat, and tell me the busiest hours and the top pickup zones.

More tested prompts: [mcp/prompts.md](mcp/prompts.md).

## Use the Python SDK

```bash
pip install -U wbxsandbox            # 0.24 or newer, Python 3.9+, no dependencies
export WBXSANDBOX_URL=https://sandbox.wbx.cz
export WBXSANDBOX_API_KEY=...        # portal → API keys
```

```python
from wbxsandbox import Sandbox

with Sandbox.create(template="base", timeout=120) as sb:
    print(sb.run("uname -sr").stdout)                    # Linux, in a fresh microVM
    print(sb.run_code("print(sum(range(100)))").stdout)  # 4950
# the sandbox is destroyed when the block ends
```

On Windows PowerShell use `$env:WBXSANDBOX_API_KEY = "..."` (or `setx` to keep it). Copy [.env.example](.env.example) if you prefer a file – never commit real keys.

---

## Use cases

| Example | What it shows |
|---|---|
| [ai-data-analyst](use-cases/ai-data-analyst/) | A small AI agent: ask a question about your data, a model writes Python, the sandbox runs it and returns charts. The data never enters the prompt. |
| [big-dataset](use-cases/big-dataset/) | Analyse 3.8 million taxi trips (65 MB Parquet) in the sandbox; only a few kilobytes of results come back. |
| [csv-dashboard](use-cases/csv-dashboard/) | Upload a CSV, compute trends, serve a dashboard and get an HTTPS link to share. |
| [share-web-app](use-cases/share-web-app/) | Run a small live web app (a team poll) in a sandbox and share it over HTTPS. |
| [untrusted-repo](use-cases/untrusted-repo/) | Clone a repository and run its tests in a microVM that can only reach GitHub and PyPI. |
| [budget-batch](use-cases/budget-batch/) | Fan out a batch of background jobs under a hard price limit. |
| [wasm-job](use-cases/wasm-job/) | Build a WebAssembly module locally and run it as a job – no VM template, no network. |

Every use case has a README with the equivalent prompt for Claude or ChatGPT, so you can try it without writing code.

## SDK basics

| Script | Feature |
|---|---|
| [01_hello.py](sdk/01_hello.py) | Create a sandbox, run a command and code, auto-cleanup |
| [02_files.py](sdk/02_files.py) | Write, read, list and remove files |
| [03_streaming.py](sdk/03_streaming.py) | Live output, stdin and exit codes |
| [04_public_url.py](sdk/04_public_url.py) | Start a web server and get its HTTPS address |
| [05_network_rules.py](sdk/05_network_rules.py) | No network, or an allowlist of domains |
| [06_background_job.py](sdk/06_background_job.py) | Fire-and-forget job, logs, result files with SHA-256 check |
| [07_batch_dependencies.py](sdk/07_batch_dependencies.py) | Batch where job B consumes job A's result |
| [08_pause_resume.py](sdk/08_pause_resume.py) | Pause for a short break, resume and extend a sandbox |
| [09_budget_and_compute.py](sdk/09_budget_and_compute.py) | Read budget, billing currency and compute classes (read-only) |
| [10_webhook_verify.py](sdk/10_webhook_verify.py) | Verify a signed job webhook (offline) |
| [11_metrics.py](sdk/11_metrics.py) | CPU and memory of a sandbox: an hour of history and a live stream |
| [12_signed_receipt.py](sdk/12_signed_receipt.py) | Signed execution receipt of a job and checking its signature |
| [13_desktop.py](sdk/13_desktop.py) ¹ | Desktop & Computer Use: open a browser window, click, take a screenshot |
| [14_sleep_and_wake.py](sdk/14_sleep_and_wake.py) | A named sandbox that falls asleep and wakes up with its files and running programs |
| [15_snapshot_and_clone.py](sdk/15_snapshot_and_clone.py) | Prepare an environment once, start new sandboxes from it |
| [16_published_app.py](sdk/16_published_app.py) ¹ | Publish an app at a permanent public address |
| [17_schedule_and_webhook.py](sdk/17_schedule_and_webhook.py) ¹ | A job that runs on a schedule or when a webhook is called |
| [18_secrets.py](sdk/18_secrets.py) | Use a saved API token without seeing its value |

¹ Paid plans, and accounts that have topped up at least US$15 in total.

Run any of them with `python sdk/01_hello.py`.

## More of the platform

The examples cover the most common tasks. The platform does more – each item links to its documentation:

| Feature | |
|---|---|
| [Sleep and wake](https://sandbox.wbx.cz/docs/sandboxes/sleep) | Named sandboxes fall asleep with their files and running programs; the next request wakes them. |
| [Network and IPv6](https://sandbox.wbx.cz/docs/sandboxes/network) | Allowlists, no network, or a public IPv6 address of the sandbox's own. |
| [Snapshots and clones](https://sandbox.wbx.cz/docs/sandboxes/snapshots) | Save a prepared disk, start new sandboxes from it, or make up to 10 copies in one call. |
| [Published apps](https://sandbox.wbx.cz/docs/sandboxes/apps) ¹ | A permanent public address, or your own domain, for an app in a sandbox. |
| [Schedules and webhooks](https://sandbox.wbx.cz/docs/jobs/schedules) ¹ | Jobs that run by themselves, each run with its own price limit. |
| [Secrets](https://sandbox.wbx.cz/docs/sandboxes/secrets) | API tokens passed to a sandbox by name and masked in the output. |
| [Execution receipts](https://sandbox.wbx.cz/docs/jobs/receipts) | Every job records what ran, on which template build, with input and output checksums – signed by WBX with Ed25519. |
| [Passing files between jobs](https://sandbox.wbx.cz/docs/jobs/inputs) | Result files of one job become the inputs of the next, without downloading them. |
| [Metrics](https://sandbox.wbx.cz/docs/sandboxes/metrics) | CPU, memory, network and disk of a running sandbox – an hour of history and a live stream. |
| [Desktop & Computer Use](https://sandbox.wbx.cz/docs/sandboxes/desktop) ¹ | A Linux desktop your agent controls with screenshots, mouse and keyboard. |
| [Terminal](https://sandbox.wbx.cz/docs/sandboxes/terminal) | `wbx connect SB_ID` opens a shell in a running sandbox. |
| [TypeScript SDK](https://github.com/WBX-Sandbox/wbxsandbox-js) | `npm install wbxsandbox` – the same features for Node.js, Deno and Bun. |
| Agent frameworks | [OpenAI Agents SDK](https://github.com/WBX-Sandbox/openai-agents-wbxsandbox), [LangChain Deep Agents](https://github.com/WBX-Sandbox/langchain-wbxsandbox), [Mastra](https://github.com/WBX-Sandbox/mastra) and [TanStack AI](https://github.com/WBX-Sandbox/tanstack-ai). |

The portal's [Examples](https://sandbox.wbx.cz/docs/examples) page has more copy-paste recipes.

## Costs and safety

- The examples create real sandboxes and jobs and are billed per second of vCPU and memory. They use short lifetimes and clean up after themselves. Current prices: https://sandbox.wbx.cz/pricing
- Price limits (`max_cost`, `max_total_cost`) are in your account's billing currency – check it with `sdk/09_budget_and_compute.py`.
- Keep API keys in environment variables or a secret store, never in code, logs or chat.
- Only run [untrusted-repo](use-cases/untrusted-repo/) and similar examples against code and sites you are allowed to test.

## Repository layout

```
use-cases/   complete tasks, each with README, prompt and script
sdk/         one script per SDK feature
mcp/         client setup and tested prompts for AI assistants
tests/       offline checks (no API key, no network) – run by CI, also against the newest SDK
```

```bash
python -m unittest discover -s tests -v
```

## Links

- Website and sign-up: https://sandbox.wbx.cz
- Documentation: https://sandbox.wbx.cz/docs
- Pricing: https://sandbox.wbx.cz/pricing

Licensed under the [MIT License](LICENSE).

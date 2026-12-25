# Connect an AI assistant over MCP

MCP server: **`https://sandbox.wbx.cz/mcp`** (streamable HTTP).

## Sign in with OAuth (assistants in a browser or app)

| Client | Steps |
|---|---|
| Claude (web, desktop) | Customize → Connectors → *Browse connectors* → search for “WBX” → *Connect* → sign in to WBX Sandbox → *Allow access*. In a chat: **+** → Connectors → turn on WBX Sandbox. Works on every Claude plan; on Team and Enterprise an organisation Owner may need to allow the connector first. |
| ChatGPT | Search for “WBX” under Apps → *Connect* → sign in → *Allow access*. In a new chat pick WBX Sandbox from the **+** menu. No Developer mode needed; in a workspace an admin may need to allow the app. |
| Claude Code, Cursor, VS Code, Codex CLI, Gemini CLI | `npx @wbx-sandbox/connect` sets up the tools it finds, after asking. Needs Node.js 18.18 or newer. |
| Claude Code by hand | `claude mcp add --transport http wbxsandbox https://sandbox.wbx.cz/mcp`, then run `/mcp` and sign in in the browser. |

Can't use the directories? Add the same server as a custom connector: in Claude under Customize → Connectors → *Add custom connector*, in ChatGPT with *Developer mode* on under Apps & Connectors → *Create* (authentication OAuth). Name `WBX Sandbox`, URL `https://sandbox.wbx.cz/mcp`. Current steps for every client: [Connect your AI assistant](https://sandbox.wbx.cz/docs/connect).

Approving access creates an API key named "… (connected app)" in your team (portal → API keys); delete it there to disconnect. Only team owners and admins can approve.

## API key (servers, CI, headless agents)

Send the key as a bearer token:

```bash
claude mcp add --transport http wbxsandbox https://sandbox.wbx.cz/mcp \
  --header "Authorization: Bearer $WBXSANDBOX_API_KEY"
```

Clients that only speak stdio can use the `wbxsandbox-mcp` helper (macOS, Windows, Linux; download in the portal → Docs → SDKs & MCP):

```json
{
  "mcpServers": {
    "wbxsandbox": {
      "command": "/path/to/wbxsandbox-mcp",
      "args": ["-url", "https://sandbox.wbx.cz"],
      "env": { "WBXSANDBOX_API_KEY": "YOUR_API_KEY" }
    }
  }
}
```

Keep the key in `env`, not in `args`: arguments are visible to other programs on the computer. Keep keys out of chats, logs and repositories.

## Tools

| Area | Tools |
|---|---|
| Sandboxes | `create_sandbox`, `list_sandboxes`, `list_templates`, `set_timeout`, `pause_sandbox` (puts it to sleep), `resume_sandbox`, `kill_sandbox`, `get_public_url` |
| Commands and files | `run_command`, `run_code`, `write_file`, `read_file`, `list_files`, `delete_path` |
| Jobs and batches | `run_job`, `wait_jobs`, `get_job_summary`, `get_job_logs`, `list_jobs`, `download_job_artifact`, `cancel_job`, `retry_job`, `run_batch`, `get_batch_summary`, `cancel_batch` |
| Snapshots and clones | `create_snapshot`, `list_snapshots`, `clone_sandbox` |
| Published apps ¹ | `publish_app`, `unpublish_app` |
| Schedules and webhooks ¹ | `create_trigger`, `list_triggers`, `pause_trigger`, `run_trigger` |
| Desktop ¹ | `computer_screenshot`, `computer_action` |
| Account | `get_budget`, `get_compute_classes`, `list_secrets` (names only) |

¹ Paid plans, and accounts that have topped up at least US$15 in total.

Your client shows the current list after connecting – check it there rather than relying on this page.

## Prompts

See [prompts.md](prompts.md) for prompts we have run end to end.

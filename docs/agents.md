# Configure coding agents for Cheaper Inference

| Goal | Connection | Credential |
| --- | --- | --- |
| Check whether a model can be tested before a deposit | [Agent benchmark](agent-benchmark.md) | Check availability anonymously, then get browser approval |
| Search documentation, compare model costs or inspect account usage | Streamable HTTP MCP at `https://api.cheaperinference.com/mcp` | Browser sign-in or a scoped key |
| Run Codex, OpenCode or OpenClaw on Cheaper Inference | OpenAI-compatible provider at `https://api.cheaperinference.com/v1` | Inference API key |
| Run Claude Code on Cheaper Inference | Anthropic-compatible provider at `https://api.cheaperinference.com` | Inference API key |

You can use MCP alongside a model provider. Adding MCP leaves the agent's model provider unchanged. Switching providers sends the agent's prompts and any code it includes to that provider and bills the configured wallet.

## Audit a project before switching providers

Run this command from your application directory with Node.js and npm. Choose your coding agent when prompted. The [Reduce AI Costs skill](https://github.com/cheaper-inference/reduce-ai-costs) needs no Cheaper Inference account for an audit.

```bash
npx skills add cheaper-inference/reduce-ai-costs --skill reduce-ai-costs
```

Start a new agent session and ask for a read-only comparison.

> Find the paid model calls in this project. Compare their prices with Cheaper Inference, flag any tool or streaming compatibility gaps and leave my configuration unchanged. Only estimate monthly savings if you have actual usage data.

The audit reads local files and fetches the public price list. It sends no code or usage to Cheaper Inference. Your coding agent may share context with its own model provider. Use the [offline scan](https://github.com/cheaper-inference/reduce-ai-costs/blob/main/docs/agent-install.md#check-the-install) for a local inventory without pricing.

## Connect the Cheaper Inference MCP server

In Codex CLI, register the remote server and authorize access in the browser.

```bash
codex mcp add cheaper-inference --url https://api.cheaperinference.com/mcp
codex mcp login cheaper-inference
```

In Claude Code, run the following command, then open `/mcp` and select `cheaper-inference` to sign in.

```bash
claude mcp add --transport http cheaper-inference https://api.cheaperinference.com/mcp
```

In Cursor or VS Code, add an HTTP server in MCP settings with the URL `https://api.cheaperinference.com/mcp`. Sign in from its server entry.

Start a new session and try these prompts.

> Run Cheaper Inference's get_started and list the tools this connection can use.

> Use compare_model_cost to estimate 100,000 input tokens and 10,000 output tokens for gpt-5.4 and claude-sonnet-4.6. Leave account settings unchanged.

If a tool is missing, check its [required scope](https://www.cheaperinference.com/docs#mcp-server). Any valid connection can use `get_started` and `search_docs`. Cost comparison needs `usage:read`. Balance and usage queries need `account:read`. Browser access expires after 30 days and can be revoked under **API keys**.

After comparing costs, [check benchmark availability](agent-benchmark.md) before offering a live test. If available, use `start_free_benchmark` on the hosted server or `ci_connect` and `ci_benchmark` in the local integration. A user approves the benchmark in their browser. Leave provider settings unchanged.

## Prepare an inference key and choose a model

For the provider examples below, load an inference-enabled key into `CHEAPER_INFERENCE_API_KEY` in the environment that starts the agent. Keep the key out of version control, prompts and shared settings. Use a dedicated key for testing.

Check the selected model's `supported_endpoints` and `capabilities` before enabling tools. This example requires curl and jq and makes a model lookup without generating tokens.

```bash
curl -fsS https://api.cheaperinference.com/v1/models \
  -H "Authorization: Bearer ${CHEAPER_INFERENCE_API_KEY:?Set CHEAPER_INFERENCE_API_KEY}" |
  jq -e '.data[] | select(.id == "gpt-5.4" or .id == "claude-sonnet-4.6") |
         {id, endpoint, supported_endpoints, capabilities}'
```

If a model is missing, choose an available ID from the [model catalog](https://www.cheaperinference.com/markets) that supports the same API and tools.

## Run Codex CLI with the Cheaper Inference Responses API

For Codex CLI 0.134.0 or later, save the following as `~/.codex/cheaper-inference.config.toml` using the default Codex home. This [named profile](https://developers.openai.com/codex/config-advanced/) keeps the normal provider in place for other sessions.

```toml
model = "gpt-5.4"
model_provider = "cheaper-inference"

[model_providers.cheaper-inference]
name = "Cheaper Inference"
base_url = "https://api.cheaperinference.com/v1"
wire_api = "responses"
env_key = "CHEAPER_INFERENCE_API_KEY"
```

Launch the profile from the shell with the key loaded. Codex appends `/responses` to the base URL.

```bash
codex --profile cheaper-inference
```

## Run Claude Code with Cheaper Inference Messages

In Bash or Zsh, launch Claude Code in a subshell so the [gateway settings](https://code.claude.com/docs/en/llm-gateway-connect) apply only to this session. Claude Code adds `/v1/messages` to the bare host. A base URL ending in `/v1` creates a duplicate path.

```bash
(
  unset ANTHROPIC_API_KEY
  export ANTHROPIC_BASE_URL="https://api.cheaperinference.com"
  export ANTHROPIC_AUTH_TOKEN="${CHEAPER_INFERENCE_API_KEY:?Set CHEAPER_INFERENCE_API_KEY}"
  export ANTHROPIC_MODEL="claude-sonnet-4.6"
  claude
)
```

Run `/status` and verify the base URL and credential source before sending a prompt. Claude Code settings can override shell variables.

## Configure Cursor Ask and Agent

In **Cursor Settings → Models**, enter a dedicated Cheaper Inference key in the OpenAI API key field. Enable **Override OpenAI Base URL** and enter `https://api.cheaperinference.com/v1`. Select an available OpenAI-family model such as `gpt-5.4`. Test Ask and then a harmless Agent edit in a scratch file.

The override applies globally to OpenAI-family models in Cursor. Other model families and Tab completion use separate connections. Cursor sends requests from its own service, so a key restricted to your workstation IP may be refused. Follow your organization's network policy. Restore the previous URL and key together to roll back.

## Add Cheaper Inference as an OpenCode v2 provider

Merge this [custom provider](https://opencode.ai/docs/providers/) into `opencode.jsonc`. Start OpenCode with `CHEAPER_INFERENCE_API_KEY` available, open `/models` and select `cheaper-inference/gpt-5.4`.

```json
{
  "$schema": "https://opencode.ai/config.json",
  "providers": {
    "cheaper-inference": {
      "name": "Cheaper Inference",
      "env": ["CHEAPER_INFERENCE_API_KEY"],
      "package": "@opencode/ai/providers/openai-compatible",
      "settings": { "baseURL": "https://api.cheaperinference.com/v1" },
      "models": { "gpt-5.4": { "name": "GPT-5.4" } }
    }
  }
}
```

## Add Cheaper Inference to OpenClaw

Merge this [OpenAI-compatible provider](https://docs.openclaw.ai/providers/openai-compatible) into `~/.openclaw/openclaw.json`. Set `CHEAPER_INFERENCE_API_KEY` in the gateway process environment. Keep the variable reference below literal in the file.

```json
{
  "models": {
    "mode": "merge",
    "providers": {
      "cheaper-inference": {
        "baseUrl": "https://api.cheaperinference.com/v1",
        "apiKey": "${CHEAPER_INFERENCE_API_KEY}",
        "api": "openai-completions",
        "models": [{ "id": "gpt-5.4", "name": "GPT-5.4" }]
      }
    }
  }
}
```

In chat, use `/model cheaper-inference/gpt-5.4 -s` for the current session. Check `/model status`. If an allowlist blocks the selection, choose an approved model or ask your administrator to add the exact provider and model ID. Use `/model default -s` to restore the session default.

## Verify inference routing

In the selected client, send a short prompt such as “Reply with OK without calling tools.” This uses wallet funds. In **Dashboard → Requests**, check the model, status and charge. If the response appears only in the client, confirm the active provider and the environment of the process that launched it. The MCP connection can succeed independently.

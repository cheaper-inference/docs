# Cheaper Inference

Cheaper Inference serves OpenAI-compatible Chat Completions and Responses, Anthropic Messages, and a hosted MCP server for account and pricing tools.

## Developer guides

Start with the [live pricing API](docs/pricing.md). It returns current model prices without an account or an API key.

| Task | Guide |
| --- | --- |
| Test chat, streaming and tools before paying | [Check free benchmark availability and run a test](docs/agent-benchmark.md) |
| Send a request in curl, Python or Node.js | [Chat Completions, Responses and Messages](docs/integrations.md) |
| Move an existing app to Cheaper Inference | [Model matching, rollout and rollback](docs/migration.md) |
| Estimate spend or require a minimum discount | [Pricing, billing units and price ceilings](docs/pricing.md) |
| Fix a failed call or resume a tool conversation | [API errors, retries and recovery](docs/errors.md) |
| Configure a coding agent | [MCP, Codex, Claude Code, OpenCode and OpenClaw](docs/agents.md) |

[API reference](https://www.cheaperinference.com/api-reference) · [Model catalog](https://www.cheaperinference.com/markets) · [Documentation index for agents](https://www.cheaperinference.com/llms.txt)

## Look up a price

Fetch the current estimate for one model. This request runs without credentials and generates no tokens.

```bash
curl -fsS https://api.cheaperinference.com/public/models/gpt-5.4-mini
```

For text, `input_per_million` and `output_per_million` are USD rates per million tokens. Verify your key's access with `GET /v1/models` before sending an inference request.

## Related projects

The [Cheaper Inference plugin](https://github.com/cheaper-inference/cheaper-inference-plugin) includes MCP installation files. The [Reduce AI Costs skill](https://github.com/cheaper-inference/reduce-ai-costs) estimates savings for an existing application.

See [Maintaining the guides](MAINTAINING.md) for checks and Context7 setup.

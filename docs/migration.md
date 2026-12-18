# Migrate an application to Cheaper Inference

Before changing providers, [check whether a free benchmark is available](agent-benchmark.md). It can test chat, streaming and tool calls with fixed samples after browser approval. Verify your application's actual workload separately.

Keep the original client available for rollback. Configure a second client with its own base URL and Cheaper Inference key. Switch both values together so each credential goes only to its intended host.

## Choose the right base URL

| Current client | Cheaper Inference base URL | Method or path |
| --- | --- | --- |
| OpenAI Python and Node.js, including apps using OpenRouter through these SDKs | `https://api.cheaperinference.com/v1` | `chat.completions.create` |
| OpenAI Responses and Codex | `https://api.cheaperinference.com/v1` | `responses.create` or `/responses` |
| Official Anthropic Python and Node.js SDKs, Claude Code | `https://api.cheaperinference.com` | `/v1/messages` |
| Vercel AI SDK Anthropic adapter | `https://api.cheaperinference.com/v1` | `/messages` |

For raw HTTP, send `Authorization: Bearer` followed by a space and the Cheaper Inference key. The Messages endpoint also accepts `x-api-key`. Use a dedicated inference key with a test budget.

## Match models by ID and endpoint

Use the [pricing API](pricing.md) for a preliminary cost estimate. Then use your application's key to check access. The following Bash example requires curl and jq. It accepts either a canonical ID or an exact alias and fails if the match is missing or ambiguous.

```bash
set -o pipefail
model='gpt-5.4'
endpoint='/v1/chat/completions'
curl -fsS --max-time 30 https://api.cheaperinference.com/v1/models \
  -H "Authorization: Bearer ${CHEAPER_INFERENCE_API_KEY:?Set CHEAPER_INFERENCE_API_KEY}" |
  jq -e --arg model "$model" --arg path "$endpoint" '
    [.data[] | select(.id == $model or ((.aliases // []) | index($model)))
      | select(.supported_endpoints | index($path))]
    | if length == 1 then .[0] | {id, capabilities, pricing}
      else error("Choose one available model ID for this endpoint") end'
```

Use the returned `id`. Preserve dated versions when your application relies on them. When moving from OpenRouter, check the complete vendor-qualified name before changing it. Stripping a prefix or a routing suffix can silently change the model. Remove provider-specific routing fields and review their equivalents explicitly.

## Switch an OpenAI Python client for a test run

Install `openai` and set `CHEAPER_INFERENCE_API_KEY` and `CHEAPER_INFERENCE_MODEL` from the previous step. To try the new client in a single process, set `USE_CHEAPER_INFERENCE=1` for that process. The original path uses `OPENAI_API_KEY` and `OPENAI_MODEL`. Each execution sends one billable request to the selected service.

```python
import os
from openai import OpenAI

if os.getenv("USE_CHEAPER_INFERENCE") == "1":
    client = OpenAI(
        api_key=os.environ["CHEAPER_INFERENCE_API_KEY"],
        base_url="https://api.cheaperinference.com/v1",
    )
    model = os.environ["CHEAPER_INFERENCE_MODEL"]
else:
    client = OpenAI(
        api_key=os.environ["OPENAI_API_KEY"],
        base_url="https://api.openai.com/v1",
    )
    model = os.environ["OPENAI_MODEL"]

reply = client.chat.completions.create(
    model=model,
    messages=[{"role": "user", "content": "What is 6 times 7? Reply with a number."}],
)
print(reply.choices[0].message.content)
```

To roll back, unset `USE_CHEAPER_INFERENCE` and restart the process. For Node.js, change the OpenAI client options `apiKey` and `baseURL` together. See [working SDK examples](integrations.md).

## Preserve tool calls and conversation history

- For **Chat Completions**, keep the assistant's `tool_calls` message. Append one `role: "tool"` message with the matching `tool_call_id` per result.
- For **Responses**, start a new chain when changing providers. Keep input, output items and tool results locally for stateless use. Only chain a returned ID when the response confirms storage. See [tool replay](errors.md#recover-from-previous_response_not_found-on-v1responses).
- For **Anthropic Messages**, keep the top-level `system` field and the original content blocks. Match each `tool_result.tool_use_id` to its `tool_use.id`. The official SDK appends the version itself.

## Verify a small sample before switching traffic

1. Test a short prompt and a representative long prompt with the same model settings. Check output quality, streaming, structured output, tool arguments and result handling. Use simulated tools for actions with side effects.
2. Confirm that data retention, region and provider requirements still hold. Preserve required restrictions on failure. If you require a [price ceiling](pricing.md#check-availability-and-enforce-a-price-ceiling), test how the application handles unavailable capacity.
3. Record latency, token usage, errors and the `x-ci-request-id` header. Compare actual charges for the same workload in [Requests](https://www.cheaperinference.com/dashboard/requests), including cache reads and writes.
4. Move a small share of new sessions first. Keep each conversation on one provider until it finishes. If the results miss your requirements, switch new sessions back to the original client and [diagnose the failure](errors.md).

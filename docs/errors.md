# Troubleshoot Cheaper Inference API requests

If you have no key and only want to evaluate a model, [check free benchmark availability](agent-benchmark.md). A benchmark credential cannot authorize your application.

## Check a Cheaper Inference API key without generating tokens

With `CHEAPER_INFERENCE_API_KEY` set in your server environment, request the authenticated model catalog. This check prints just the HTTP status. A `200` confirms catalog access. Inference also requires the right scope, an allowed model and sufficient funds.

```bash
curl --silent --show-error --max-time 20 \
  --output /dev/null --write-out 'HTTP %{http_code}\n' \
  --header "Authorization: Bearer ${CHEAPER_INFERENCE_API_KEY:?Set CHEAPER_INFERENCE_API_KEY}" \
  https://api.cheaperinference.com/v1/models
```

## Resolve HTTP errors

On OpenAI-compatible endpoints, inspect the HTTP status, `error.type`, `error.code` and `error.param`. Anthropic Messages returns `type: "error"` with a nested `error.type` and `error.message`. Use the message to diagnose the request. Its wording can change.

| HTTP status | What to check |
| --- | --- |
| 400 or 422 | Check the exact model ID and `supported_endpoints` in `GET /v1/models`. Correct the field in `error.param`. For `context_length_exceeded`, trim history or lower the output cap. |
| 401 | For `invalid_api_key` or `api_key_expired`, verify that the running process loaded an active Cheaper Inference key. Restart it after rotating a secret. |
| 402 | `insufficient_balance` means the wallet needs funds. Pause requests until the balance is sufficient. |
| 403 | For `model_not_allowed`, `insufficient_scope` or `ip_not_allowed`, check the key's model list, permissions and approved IP ranges with its owner. |
| 404 | For `model_not_found`, check the model ID against the current catalog. Otherwise inspect the final URL. The official Anthropic SDK adds `/v1/messages` to `https://api.cheaperinference.com`. The OpenAI SDK expects `https://api.cheaperinference.com/v1`. Use exactly one `/v1`. |
| 413 | Reduce payload size. For large inline images, use a supported upload or an image URL the provider can access securely. |
| 429 | For rate or concurrency limits, slow down or reduce parallel requests. For `daily_request_limit` or `monthly_budget`, wait for reset or ask the key owner to review the limit. Funding the wallet leaves the key budget unchanged. |
| 500, 502, 503 or 504 | Check for a temporary provider failure or timeout. For `prompt_cache_unavailable` or `zdr_capacity_unavailable`, check for a route that meets the required caching or zero data retention policy. For [price ceilings](pricing.md#check-availability-and-enforce-a-price-ceiling), `min_discount_unavailable` means no route meets the requested discount. Preserve those requirements on retries. |

## Recover from previous_response_not_found on /v1/responses

Responses are stateless by default. To opt in, enable **Stored responses** under [Provider routing](https://www.cheaperinference.com/dashboard/keys/routing) for the key before the first turn. Eligible AWS Bedrock routes retain input and output for 30 days. Zero data retention disables storage. Send `store: true` only when retention is acceptable.

Only reuse a response ID if the final response reports `store: true` and you are still in the same workspace or personal account. For streaming, read `response.completed`. If storage was unavailable or the lookup fails, omit `previous_response_id` and send the full history. Reuse the tool result to avoid performing an action twice.

This Python helper builds a request body for one completed function call. It expects the original input as a list of items, the first response as decoded JSON, and the existing tool output as a string. Send the result as JSON to `POST /v1/responses` with the same model and any required instructions and tool definitions.

```python
def replay_tool_result(model, original_input, first_response, call_id, result):
    return {
        "model": model,
        "store": False,
        "input": [
            *original_input,
            *first_response["output"],
            {"type": "function_call_output", "call_id": call_id, "output": result},
        ],
    }
```

Use the function call's `call_id`, distinct from the output item's `id`. If several calls were issued, include the corresponding result for each.

## Retry transient failures safely

Honor `Retry-After` when supplied. For temporary rate limits and transport failures, use bounded exponential backoff with jitter. Check your SDK's automatic retries before adding another retry loop. A stream can begin with HTTP 200 and fail later. Inspect its final event and reconcile any tool actions before retrying.

For support, keep the UTC time, endpoint, model ID, status, error code and `x-ci-request-id` response header when available. Remove credentials, prompt contents and tool data from reports.

[Cheaper Inference error reference](https://www.cheaperinference.com/docs#errors) · [Stored responses and tool results](https://www.cheaperinference.com/docs#quick-start)

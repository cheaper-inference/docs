# Cheaper Inference live pricing API

Use [the public model catalog](https://api.cheaperinference.com/public/models) to look up prices before signing up. Both public endpoints accept anonymous GET requests and run no inference. They use the API host **without** the `/v1` prefix.

| Path | Response |
| --- | --- |
| `/public/models` | A JSON object with a `models` array. Each item contains an ID, capabilities, supported endpoints and prices. |
| `/public/models/{model_id}` | A single model object. Match the exact case of `id` and preserve any slashes. |
| `/public/models?zdr=true` | The catalog and rates for zero data retention. Request ZDR separately when running inference. |

To measure latency and actual charges for fixed samples, [check benchmark availability](agent-benchmark.md) after comparing prices. The catalog alone provides estimates.

## Get token rates with curl

Fetch the advertised rates for one model. The example uses [gpt-5.4-mini](https://www.cheaperinference.com/models/gpt-5.4-mini). Replace it with a current catalog ID if needed.

```bash
curl -fsS --max-time 20 https://api.cheaperinference.com/public/models/gpt-5.4-mini
```

To find text models that support streaming Chat Completions, filter the full response with `jq`. The columns are model ID, input USD per million tokens and output USD per million tokens.

```bash
curl -fsS --max-time 30 https://api.cheaperinference.com/public/models |
  jq -r '.models[] | select(.model_type == "text" and .supports_streaming)
    | select(.supported_endpoints | index("/v1/chat/completions"))
    | [.id, .input_per_million, .output_per_million] | @tsv'
```

A `404` on a single model means the ID is unknown or unavailable in the public catalog. Refresh the list and check the spelling. On `503`, retry with bounded backoff and show the price as unavailable until a fresh read succeeds.

## Estimate uncached text costs in Python

For one ordinary text request, multiply each token count by its rate, add the two amounts, then divide by 1,000,000. The API returns decimal strings. Python's standard library can calculate the estimate without converting rates to floats.

```python
import json
from decimal import Decimal
from urllib.parse import quote
from urllib.request import urlopen

model_id = "gpt-5.4-mini"
input_tokens, output_tokens = 2_000, 500
url = "https://api.cheaperinference.com/public/models/" + quote(model_id, safe="/")
with urlopen(url, timeout=20) as response:
    model = json.load(response)

if model["model_type"] != "text":
    raise ValueError("This estimate only covers text models")
threshold = model.get("input_token_price_threshold")
if threshold is not None and input_tokens > threshold:
    raise ValueError("Check the model's long-context rates before estimating")

def estimate(prefix=""):
    prompt = model.get(prefix + "input_per_million")
    completion = model.get(prefix + "output_per_million")
    if prompt is None or completion is None:
        return None
    return (input_tokens * Decimal(prompt) + output_tokens * Decimal(completion)) / 1_000_000

cost = estimate()
if cost is None:
    raise ValueError("Missing token rates")
print(f"{model['id']} estimated cost: ${cost:.8f} USD")
reference = estimate("reference_")
if reference is not None and reference > 0:
    print(f"Estimated savings vs. list: {(1 - cost / reference):.2%}")
```

For a monthly comparison, price each request with its applicable rates and add the costs before computing savings. A missing reference rate means the list-price comparison is unavailable. The catalog's `discount_percent` may reflect a different mix of input and output tokens.

## Handle other billing units

- For **prompt caching**, split ordinary input, cache reads and cache writes into separate token counts. Apply `cache_read_per_million` and `cache_write_per_million` where published. Count each token once.
- For **long context**, compare the full prompt token count, including cached tokens, with `input_token_price_threshold`. If exceeded, check `above_threshold.applies_when` and the advertised rates for that tier. Some tiers depend on the serving provider. An applicable premium covers the whole request.
- For **media** billed by unit, read `media_unit`, `media_input_unit_price`, `media_unit_price` and any resolution-specific `media_prices`. Multiply by the number of units directly.

## Check availability and enforce a price ceiling

The public catalog gives an estimate. The actual charge depends on the route, request and usage. Before output begins, the gateway can try another eligible provider for the same model. Zero data retention, a region restriction or a pinned provider can raise the price above list. Use the `x-ci-request-id` response header to find the final charge in the dashboard.

For a minimum discount of 10% off published list rates, include `"min_discount_percent": 10` in a Chat Completions, Completions, Messages or Responses request. The gateway checks input and output rates separately. If no eligible route clears the ceiling, it returns `503 min_discount_unavailable`. Preserve the ceiling on retries. A model without a known list price returns `400 list_price_unknown`.

## Keep an authenticated pricing cache current

Authenticated endpoints use a Cheaper Inference API key. `GET /v1/models` returns the catalog available to that key with rates under `data[].pricing`. This shape differs from the flat public model records.

For ongoing updates, use `GET /v1/pricing/changes?since=<RFC3339 timestamp>` with the `usage:read` scope. Keep `since` fixed while passing `next_cursor` as `cursor` through all pages. Remove entries marked `removed` and upsert the others. After processing the last page, save the newest `changed_at` for the next poll. The starting timestamp is inclusive, so deduplicate by model ID and change time. Periodically reconcile against the full catalog using `pricing_version`.

See the [API reference](https://www.cheaperinference.com/api-reference), [pricing and routing guide](https://www.cheaperinference.com/docs#models-and-pricing) and [price ceiling examples](https://www.cheaperinference.com/docs#price-ceiling).

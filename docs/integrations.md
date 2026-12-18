# Make a request with Cheaper Inference

Use the [public pricing API](pricing.md) to explore models without an account. To try fixed sample requests first, [check free benchmark availability](agent-benchmark.md).

For the examples below, fund your wallet and create a key with **Run inference** in [API keys](https://www.cheaperinference.com/dashboard/keys). Set a spending limit for testing. Each generation example below makes one billable request.

## Load a key for a local test

For a deployed app, supply `CHEAPER_INFERENCE_API_KEY` through your server's secret manager. For a local Bash test, the following prompt keeps the value out of shell history. Keep keys out of client-side JavaScript and shared files.

```bash
read -r -s -p 'Cheaper Inference API key: ' CHEAPER_INFERENCE_API_KEY
printf '\n'
export CHEAPER_INFERENCE_API_KEY
```

## Find models that support an endpoint

Use the same key as your application. This curl and jq example lists streaming text models for Chat Completions without running inference. Change the path to `/v1/responses` or `/v1/messages` to check other APIs.

```bash
curl -fsS --max-time 30 'https://api.cheaperinference.com/v1/models?type=text&streaming=true' \
  -H "Authorization: Bearer ${CHEAPER_INFERENCE_API_KEY:?Set CHEAPER_INFERENCE_API_KEY}" |
  jq -r '.data[] | select(.supported_endpoints | index("/v1/chat/completions")) | .id'
```

Replace the example model IDs below with IDs available to your key. Test the exact features you need on the selected model, especially tools and structured output.

## Send a Chat Completions request with curl

Send a bearer token and a JSON body to `POST /v1/chat/completions`. Read the reply from `choices[0].message.content`. Save the `x-ci-request-id` response header to look up the charge in [Requests](https://www.cheaperinference.com/dashboard/requests).

```bash
curl --fail-with-body --silent --show-error --include \
  https://api.cheaperinference.com/v1/chat/completions \
  -H "Authorization: Bearer ${CHEAPER_INFERENCE_API_KEY:?Set CHEAPER_INFERENCE_API_KEY}" \
  -H 'Content-Type: application/json' \
  -d '{"model":"gpt-5.4","messages":[{"role":"user","content":"Reply with OK."}]}'
```

## Stream Chat Completions with the OpenAI Python SDK

Install with `python -m pip install -U openai`. The SDK appends `/chat/completions` to the base URL. This example prints text as it arrives and ignores events with no text.

```python
import os
from openai import OpenAI

client = OpenAI(
    base_url="https://api.cheaperinference.com/v1",
    api_key=os.environ["CHEAPER_INFERENCE_API_KEY"],
)
stream = client.chat.completions.create(
    model="gpt-5.4",
    messages=[{"role": "user", "content": "Name three primary colors."}],
    stream=True,
)
for chunk in stream:
    if chunk.choices:
        print(chunk.choices[0].delta.content or "", end="", flush=True)
print()
```

## Call the Responses API with the OpenAI Node.js SDK

Run `npm install openai` and save this as `answer.mjs`. Run `node answer.mjs` on the server. Responses uses `input` and the SDK's `output_text` helper. This request keeps conversation state in the application.

```javascript
import OpenAI from "openai";

const apiKey = process.env.CHEAPER_INFERENCE_API_KEY;
if (!apiKey) throw new Error("Set CHEAPER_INFERENCE_API_KEY");
const client = new OpenAI({
  apiKey,
  baseURL: "https://api.cheaperinference.com/v1",
});
const response = await client.responses.create({
  model: "gpt-5.4",
  input: "Give one use for a queue in a web application.",
  store: false,
});
console.log(response.output_text);
```

For a follow-up with tool output, keep the original input and all output items. See [how to continue a tool call](errors.md#recover-from-previous_response_not_found-on-v1responses).

## Send Messages with the Anthropic Python SDK

Install with `python -m pip install -U anthropic`. The official SDK adds `/v1/messages`, so use the bare host. A Messages response contains content blocks. Read text blocks explicitly.

```python
import os
from anthropic import Anthropic

client = Anthropic(
    base_url="https://api.cheaperinference.com",
    api_key=os.environ["CHEAPER_INFERENCE_API_KEY"],
)
message = client.messages.create(
    model="claude-sonnet-4.6",
    max_tokens=128,
    messages=[{"role": "user", "content": "Summarize HTTP caching in one sentence."}],
)
for block in message.content:
    if block.type == "text":
        print(block.text)
```

If the call fails, check [HTTP errors and retry behavior](errors.md). For additional SDKs, see the [integration directory](https://www.cheaperinference.com/docs/integrations).

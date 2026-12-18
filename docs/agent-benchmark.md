# Benchmark Cheaper Inference before funding a wallet

## Check whether a free benchmark is available

After a [price comparison](pricing.md), check availability with this anonymous request. It sends no prompts, project files or credentials and does not start a benchmark.

```bash
curl -fsS --max-time 10 https://api.cheaperinference.com/public/agent-benchmark
```

Offer the trial only if the request succeeds and the JSON field `available` is the boolean `true`. If the endpoint is missing, fails or returns anything else, stick to estimates from the [public catalog](https://api.cheaperinference.com/public/models). Never fall back to a paid request.

When available, eligible users can approve **$1 of benchmark credit for one hour** without a card, deposit or copied API key. Browser sign-in and a verified account are required. Approval covers only fixed sample requests. Keep the user's code and prompts local.

## Run the benchmark from a coding agent

The default is `deepseek-v4.1-flash-1214`. If the user selected another model, verify that its exact ID supports `/v1/chat/completions` in the catalog. Ask the user to approve a live test of that model before proceeding.

- **Hosted MCP**. If listed, call `start_free_benchmark` with the selected model. Give the user the browser link. The user approves and runs the test there. If they choose to share a result receipt, pass its `receipt_id` to `get_free_benchmark_result` within an hour to read the measurements. These tools are unavailable in sample workspaces and read-only sessions.
- **Local MCP**. Call `ci_connect`. Show the returned link and matching code. After browser approval, pass the returned session handle and model to `ci_benchmark`. Keep the credential inside the local integration.
- **Browser**. Open the [benchmark page](https://www.cheaperinference.com/agent/benchmark) or append `?model=` followed by a URL-encoded model ID. The user reviews the request in their browser.

### Use the local CLI

On macOS or Linux with Node.js 22 or newer, the user can run this command in an interactive terminal instead. First check availability as described above.

```bash
npx --package=https://www.cheaperinference.com/downloads/keak-cheaper-inference-agent-0.1.1.tgz cheaper-inference-agent connect
```

To override the default, append the model ID after `connect` and after the session handle when resuming. Open the link, sign in and confirm the browser code matches the terminal before approving. Never paste a credential into a chat.

If output is piped, the command returns a local session handle. Set `TRIAL_SESSION` to that handle locally. After browser approval, resume on the same computer with the same model.

```bash
npx --package=https://www.cheaperinference.com/downloads/keak-cheaper-inference-agent-0.1.1.tgz cheaper-inference-agent benchmark "${TRIAL_SESSION:?Set the local trial session}"
```

See the [live agent guide](https://www.cheaperinference.com/docs/agent-benchmark.md) for current availability and setup.

## Interpret the results and stop before paid access

Report each test's compatibility, elapsed time and settled charge against the credit. Include time to first output for streaming when available. Mark missing measurements as unknown. A failed test may still consume credit.

These samples test the Chat Completions protocol. Verify your own endpoint, SDK and workload separately before [migrating](migration.md). Keep existing traffic unchanged. Ongoing agent spending requires a new browser approval with a monthly budget. Only request that step when the user asks.

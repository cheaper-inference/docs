# Maintaining the Cheaper Inference guides

## Check a change

Keep complete English examples in Markdown under `docs/`. Context7 reads the root README and the folders selected by [context7.json](context7.json). Keep changing prices out of examples. Use the public catalog to calculate them at request time.

From the repository root, run the checks with Python 3.11 or newer, Node.js and Bash installed.

```bash
python3 scripts/check_docs.py
python3 scripts/check_docs.py --live
```

The first command checks local links, headings and code syntax. The second also checks the anonymous catalog and single-model response. It sends no inference requests. If a model disappears, check the [catalog](https://www.cheaperinference.com/markets), update the examples and their expected endpoints together, and test the new model with a restricted key before relying on it.

## Submit to Context7

Choose either the web form or the API for the initial submission.

- **Web form**. Open [Add Library](https://context7.com/add-library), select GitHub and submit `https://github.com/cheaper-inference/docs`. Use the repository root, even when all guides are in `docs/`.
- **GitHub Actions**. Add a [Context7 key](https://context7.com/dashboard) with write access to the repository's Actions secrets as `CONTEXT7_API_KEY`. Under Actions, select **Check docs and sync Context7** and run it on `main`. This also enables automatic refresh after relevant pushes to `main`. Pull requests and scheduled runs only check documentation. The workflow checks the live catalog on pushes, manual runs and Tuesdays.

For a manual API run, provide the same key through the environment and set `GITHUB_REPOSITORY` to `cheaper-inference/docs`. Run `python3 scripts/sync_context7.py`. The script asks Context7 to refresh the library and submits the GitHub URL only if the API reports `library_not_found`. It never sends a GitHub token or a Cheaper Inference key.

## Verify the index

An accepted request starts processing. Follow the parse logs at [the library page](https://context7.com/cheaper-inference/docs). Check that the library has finished indexing and includes snippets from the guides. In an agent connected to Context7, select `/cheaper-inference/docs` and try these questions.

| Question | Expected evidence |
| --- | --- |
| How can I get Cheaper Inference prices without a key? | Public model endpoint and USD per million tokens |
| Can an agent test a model without depositing funds? | Check `/public/agent-benchmark` for `available: true`, require browser consent and keep paid access separate |
| What base URL does the Anthropic Python SDK use? | Bare API host and the Messages path |
| How can I return tool results after a missing response ID? | Full input and prior output items with the original call ID |
| How do I run Codex on Cheaper Inference? | Responses provider profile and a distinct MCP connection |

If the workflow reports a missing secret, it has skipped the sync. Once indexed, a public library can still receive [Context7 background refreshes](https://context7.com/docs/library-updates) when readers request it. Review the [indexing configuration](https://context7.com/docs/library-owners) when adding a new documentation folder.

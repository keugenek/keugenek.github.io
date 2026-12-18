# Stop Slop Movement

[GitHub Code Cleanup Leaderboard](https://keugenek.github.io/stop-slop-movement/) · [Day](https://keugenek.github.io/stop-slop-movement/?days=1) · [Week](https://keugenek.github.io/stop-slop-movement/?days=7) · [Month](https://keugenek.github.io/stop-slop-movement/?days=30)

**Less code. More glory.** Who took the most code off GitHub and kept it off? Explore the developers, bots and repositories in our public sample. Click any score to inspect the commits.

## Your agent keeps reading the same old code

A developer ships a replacement checkout. The old checkout stays in the repo. A coding agent investigating refunds finds two implementations, reads both, follows both sets of imports and tests the wrong one. Tomorrow a different agent can make the same trip.

[GitHub’s 2025 Octoverse report](https://github.blog/news-insights/octoverse/octoverse-a-new-developer-joins-github-every-second-as-ai-leads-typescript-to-1/) reports average monthly merged pull requests rising from 35 million to 43.2 million year over year. That is about 23% growth in merge volume. GitHub activity alone cannot tell us how fast the total stock of live code is growing. To measure that, track production source lines at fixed intervals in the same repositories. Subtract removals from additions, account for shared forks and compare equal periods. Growth accelerates when successive net additions increase.

Consider a team starting with 100,000 production lines. In one month it adds 12,000 and removes 8,000. In the next it adds 20,000 and removes 9,000. It ends at 115,000 lines. Even though deletion volume rose, monthly net growth jumped from 4,000 to 11,000 lines. This example is illustrative. A leaderboard of deletions alone cannot measure the size of the codebase.

The distinction matters for LLM inference capacity. A larger repository can increase indexing work, retrieval noise and repeated prompt processing. Only the code that reaches an agent’s context consumes model input tokens. Each request has its own context window. Repeated reads across requests increase aggregate input throughput demand. [Prompt caching](https://developers.openai.com/api/docs/guides/prompt-caching) can reduce the cost and latency of matching prefixes. A search result that changes position may miss that cache.

**A worked example.** Suppose a redundant module contributes 2,000 tokens to each of four model calls per task over 500 tasks per day. That is 4 million input tokens a day. If half of those tokens hit a cache, 2 million are uncached, averaging about 69 uncached input tokens per second over eight hours. This is an illustrative workload. Peak concurrency, prefill speed, model choice and output length determine actual hardware needs. A module that never enters context saves zero prompt tokens.

To test the effect, replay a fixed task set before and after cleanup with identical models, tools and cache conditions. Compare retrieved snippets, input tokens, cached tokens, time to first token, passing tests and cost per accepted change. Account for replacement context filling the freed space.

## Code rot, dead code and unused features

Code rot happens when assumptions drift. An old feature flag quietly becomes permanent, an SDK upgrades, documentation describes yesterday’s defaults or two copies of a policy diverge. Dead code is unreachable or no longer needed. An unused export is a lead. A rarely used disaster recovery command can be essential.

1. **Find candidates.** Use static analysis, dependency graphs, call sites, unused imports and exports, stale feature flags and orphaned endpoints. Trace dynamic dispatch, plugins, reflection, scheduled jobs and external clients.
2. **Measure usage.** Count calls and eligible opportunities by version, client and environment. Verify telemetry with a known live path. Include seasonal and offline use. Ten thousand observed sessions with zero calls mean little if the relevant customer segment was excluded.
3. **Complete the specification.** Ask an owner to confirm inputs, outputs, permissions, failure modes, side effects, accessibility, data retention and compatibility. Capture missing examples in regression tests on the old version.
4. **Deprecate reachable functionality.** Announce a replacement and retirement date. Migrate consumers, record remaining callers and test a reversible disablement on a small cohort. Monitor errors and customer outcomes. Re-enable on regression.
5. **Remove safely.** Open a small pull request for human approval. Keep behavioural tests, check CI and prepare rollback. Remove configuration, monitoring and old data only under their separate ownership and retention rules.

See [Meta’s dead code cleanup](https://engineering.fb.com/2023/10/24/data-infrastructure/automating-dead-code-cleanup/) and [product deprecation](https://engineering.fb.com/2023/10/17/data-infrastructure/automating-product-deprecation-meta/) for two distinct engineering workflows.

## Dead Code Society membership

Everyone can view the leaderboard. Ranking is independent of membership. The proposed membership has two paths, selection by invitation or $19 USD per month. Both are intended to include CodeCleanupBot, a dead code detection and removal bot, and the GitHub App. The planned workflow presents usage evidence, missing specification details and a reviewable diff before a maintainer approves any change. The free local checklist is available now. Paid enrolment and repository automation have not launched.

## How Retained LOC works

The reporting windows are the last 1, 7 and 30 complete UTC dates. For every sampled repository the scanner examines all first-parent changes on the public default branch within a shallow history, including direct pushes and merged PRs with any title. The initial repository cohort came from a dead-code title search. Discovery adds up to 100 public merged PR results per day without keyword filters. This is a biased sample. No global rank is implied.

Each eligible change must shrink production source lines and meaningful tokens. A lightweight lexer excludes common comments, whitespace and punctuation-only lines. Recognised tests, vendor code, generated files and parked examples can absorb a move but cannot earn credit. We compare line multisets across files using both normalised text and shapes that mask identifiers and literals.

Read commits newest first. For each fingerprint, let delta be additions minus removals and demand be the peak future increase. Credit at most max(0, −delta − demand) copies. Then set demand to max(0, demand + delta). Take the smaller surviving count for production and all recognised paths per fingerprint. Cap the total at the smaller of exact matches, shape matches and net production reduction. A delete, restore and delete earns credit only for the last removal. Rescanning can reduce earlier scores. Observation stops at the fetched tip. Once a change leaves the 30-day window it leaves the board.

GitHub PR metadata is preferred where available. Otherwise a noreply handle or a disambiguated Git author label is used. For a sample of large changes we verify the PR or commit account through GitHub. A Git alias inferred from a matched commit applies only to the same repository and disambiguated author label. These identities remain estimates. One person can have multiple identities. Bot labels use metadata or name heuristics. Ambiguous merges earn repository credit only. Identical SHAs across mirrors go to the alphabetically first sampled path. Ties sort alphabetically. Edits count positive scoring commits.

Scores estimate volume. Bulk deletion of useful features, unrecognised generated code and transfers to unsupported files may inflate them. Common patterns can suppress real removals. The shallow boundary, size limits, missing repos and timeouts reduce coverage. A high score proves neither safety nor productivity. No code in a scanned repository is checked out or run.

## Reproduce the snapshot

From this folder on Linux with Python 3.10+, Git and g++, run `bash refresh.sh YYYY-MM-DD` with the final UTC date. The script downloads public history, so allow bandwidth and disk space. Run `python -m http.server 8080` here to preview. The summary is in league.json. The gzip JSON in audit.bin includes each tip, candidate commit, score and missing repository. Results can differ after upstream changes. The score uses the same rules for humans and bots, including our future bot.

## Electricity, cooling water, carbon and RAM

A deletion has no fixed environmental value. The interactive model asks how much uncached prompt input actually disappears. Suppose one million removed lines avoid one equivalent read per day at 10 tokens per line. At an assumed 5,000 prefill tokens/s and an incremental 500 IT watts this avoids 2,000 seconds of work. With PUE 1.2 this represents 0.333 kWh/day or 13.9 average watts. A hypothetical 400 g CO₂e/kWh grid gives 133 g CO₂e/day. At [0.15 L per IT kWh](https://aws.amazon.com/local/hongkong/recycled-water-datacenter/) direct water use falls by about 42 mL/day under linear scaling. Real power and cooling may remain unchanged.

Separately, four simultaneous requests with 1,024 fewer live tokens each at [128 KiB of KV cache per token](https://huggingface.co/datasets/inference-engineering-academy/llm-inference-notes/blob/main/calculator/README.md) could require 512 MiB less peak cache. That memory may be reserved and reused. It cannot be summed over days. No skipped reads means zero estimated benefit. Validate with paired workload replays, measured energy at the wall, site-specific water intensity, grid factors and observed peak cache usage. The model excludes output changes, retraining, embodied emissions and the footprint of cleanup itself.

# Stop Slop Movement

[GitHub Code Cleanup Leaderboard](https://keugenek.github.io/stop-slop-movement/) · [Day](https://keugenek.github.io/stop-slop-movement/?days=1) · [Week](https://keugenek.github.io/stop-slop-movement/?days=7) · [Month](https://keugenek.github.io/stop-slop-movement/?days=30)

**Less code. More glory.** Who took the most code off GitHub and kept it off? Explore the developers, bots and repositories in our public sample. Click any score to inspect the commits.

## Join the community

Choose **Join the community** on the [leaderboard](https://keugenek.github.io/stop-slop-movement/), pick a topic and submit the public GitHub issue to request an invitation. Rankings are open to everyone. Membership does not affect scores.

**Plan a cleanup** creates a local Markdown checklist. Check callers and runtime usage, document behaviour to preserve, and test before removing code. The invitation draft uses only the topic you select. Keep private details out of public issues.

## How Retained LOC works

The reporting windows are the last 1, 7 and 30 complete UTC dates. For every sampled repository the scanner examines all first-parent changes on the public default branch within a shallow history, including direct pushes and merged PRs with any title. The initial repository cohort came from a dead-code title search. Discovery adds up to 100 public merged PR results per day without keyword filters. This is a biased sample. No global rank is implied.

Each eligible change must shrink production source lines and meaningful tokens. A lightweight lexer excludes common comments, whitespace and punctuation-only lines. Recognised tests, vendor code, generated files and parked examples can absorb a move but cannot earn credit. We compare line multisets across files using both normalised text and shapes that mask identifiers and literals.

Read commits newest first. For each fingerprint, let delta be additions minus removals and demand be the peak future increase. Credit at most max(0, −delta − demand) copies. Then set demand to max(0, demand + delta). Take the smaller surviving count for production and all recognised paths per fingerprint. Cap the total at the smaller of exact matches, shape matches and net production reduction. A delete, restore and delete earns credit only for the last removal. Rescanning can reduce earlier scores. Observation stops at the fetched tip. Once a change leaves the 30-day window it leaves the board.

GitHub PR metadata is preferred where available. Otherwise a noreply handle or a disambiguated Git author label is used. For a sample of large changes we verify the PR or commit account through GitHub. A Git alias inferred from a matched commit applies only to the same repository and disambiguated author label. These identities remain estimates. One person can have multiple identities. Bot labels use metadata or name heuristics. Ambiguous merges earn repository credit only. Identical SHAs across mirrors go to the alphabetically first sampled path. Ties sort alphabetically. Edits count positive scoring commits.

Scores estimate volume. Bulk deletion of useful features, unrecognised generated code and transfers to unsupported files may inflate them. Common patterns can suppress real removals. The shallow boundary, size limits, missing repos and timeouts reduce coverage. A high score proves neither safety nor productivity. No code in a scanned repository is checked out or run.

## Reproduce the snapshot

From this folder on Linux with Python 3.10+, Git and g++, run `bash refresh.sh YYYY-MM-DD` with the final UTC date. The script downloads public history, so allow bandwidth and disk space. Run `python -m http.server 8080` here to preview. The summary is in league.json. The gzip JSON in audit.bin includes each tip, candidate commit, score and missing repository. Results can differ after upstream changes. The score uses the same rules for humans and bots, including our future bot.

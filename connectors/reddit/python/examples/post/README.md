# Reddit Python read examples

Use the static `reddit` connection with the approved OAuth application described in the [connector guide](../../../README.md). With a running `dexcli dev` service and the project's `DEX_PROJECT_*` environment, run `uv sync --locked` and `uv run python -m examples.post.worker` from this package. Start one of the Flow types in Dex Web with a unique Flow ID. Replace the sample names and post ID with the resources you want to read.

| Flow type | Sample input |
| --- | --- |
| `RedditPostLookupPython` | `{"postId":"t3_abc123"}` |
| `RedditGetUserPython` | `{"username":"example_user"}` |
| `RedditGetSubredditPython` | `{"subreddit":"golang"}` |
| `RedditGetSubredditRulesPython` | `{"subreddit":"golang"}` |
| `RedditSearchSubredditsPython` | `{"query":"golang"}` |
| `RedditListSubredditsPython` | `{"directory":"popular","limit":10}` |
| `RedditListPostCommentsPython` | `{"postId":"t3_abc123","limit":10}` |
| `RedditListSubredditPostsPython` | `{"subreddit":"golang","sort":"top","timeWindow":"week"}` |
| `RedditSearchPostsPython` | `{"query":"generics","subreddit":"golang"}` |

Run `dexcli visualize examples/post/operations.py --python .venv/bin/python --flow RedditListPostCommentsPython --lint app --json --open=false --out /tmp/reddit-comments-fdg` to generate the comment Flow graph.

Set `DEX_FLOW_SERVICE_ADDRESS` to a local Dex service and run `uv run pytest examples/post/integration_test.py` to verify the Worker and Client path with simulated provider responses, including a 503 retry.

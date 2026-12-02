# Reddit TypeScript read examples

Use the static `reddit` connection with the approved OAuth application described in the [connector guide](../../../README.md). With a running `dexcli dev` service and the project's `DEX_PROJECT_*` environment, run `npm ci` and `npm run example:worker` from this package. Start one of the Flow types in Dex Web with a unique Flow ID. Replace the sample names and post ID with the resources you want to read.

| Flow type | Sample input |
| --- | --- |
| `RedditPostLookupTypeScript` | `{"postId":"t3_abc123"}` |
| `RedditGetUserTypeScript` | `{"username":"example_user"}` |
| `RedditGetSubredditTypeScript` | `{"subreddit":"golang"}` |
| `RedditGetSubredditRulesTypeScript` | `{"subreddit":"golang"}` |
| `RedditSearchSubredditsTypeScript` | `{"query":"golang"}` |
| `RedditListSubredditsTypeScript` | `{"directory":"popular","limit":10}` |
| `RedditListPostCommentsTypeScript` | `{"postId":"t3_abc123","limit":10}` |

For post listings and search in TypeScript, use the [topic posts Flows](../topic-posts/README.md).

Before generating a graph from TypeScript, run `npm run build` and link the local package with `ln -sfn ../.. node_modules/@superdurable/connector-reddit`.

Run `dexcli visualize examples/post/operations.ts --flow RedditListPostCommentsTypeScript --lint app --json --open=false --out /tmp/reddit-comments-fdg` to generate the comment Flow graph.

Set `DEX_FLOW_SERVICE_ADDRESS` to a local Dex service and run `npm run test:integration` to verify the Worker and Client path with simulated provider responses, including a 503 retry.

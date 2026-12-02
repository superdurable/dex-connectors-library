# WordPress Python connector

This package supports all 13 WordPress connector operations. It can read, list, create, update, and move posts and pages to Trash. It can also read and list users and update their display names. Post creation uses a Dex single-dispatch checkpoint because WordPress has no create-post idempotency key. A definite 429 or 503 may retry. An unknown outcome resends while possible sends stay below the send cap; at the cap it selects `uncertain`, which requires inspection in WordPress Posts before another creation attempt.

Set up the static `wordpress` connection in Dex Web with the site's HTTPS Site Address, WordPress username, and an application password created under **Users > Profile > Application Passwords**. The application password remains in Dex credentials. Post title and content are untrusted HTML when read from WordPress.

Page creation defaults to draft. After an interrupted send, Dex checks any saved page ID before deciding whether to send again. Malformed confirmations retry within the operation policy. Post and page deletion moves content to Trash.

In 0.2.0, custom connection implementations must also bind the ten new operation handlers.

The package replays the Go-recorded provider scenarios for all 13 operations. The runnable Flows use the static `wordpress` connection. Live WordPress authorization and provider behavior remain unverified in these tests. [Python examples](examples/README.md)

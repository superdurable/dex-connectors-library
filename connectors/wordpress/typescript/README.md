# WordPress TypeScript connector

This package supports all 13 WordPress connector operations. It can read, list, create, update, and move posts and pages to Trash. It can also read and list users and update their display names. Post creation uses a Dex single-dispatch checkpoint because WordPress has no create-post idempotency key. A definite HTTP 429 or 503 can retry. An unknown outcome resends while possible sends stay below the send cap and selects `uncertain` at the cap; a definite refusal is never resent. Inspect WordPress Posts before manually creating another post.

Configure the named `wordpress` Dex Web connection with the HTTPS Site Address, WordPress username, and an application password from **Users > Profile > Application Passwords**. Keep the password in Dex credentials. Published post title and content contain untrusted HTML and must be sanitized before display.

Page creation defaults to draft. After an interrupted send, Dex checks any saved page ID before deciding whether to send again. Malformed confirmations retry within the operation policy. Post and page deletion moves content to Trash.

In 0.2.0, custom connection implementations must also bind the ten new operation handlers. WordPress resource IDs and pagination fields in the new operations use `SignedInteger`, as does the existing `CreatedPost.id`. Use `exactIntegerJSONCodec` for Flow values that contain these fields, including Attributes that persist a `CreatedPost`.

The package replays the Go-recorded provider scenarios for all 13 operations. The runnable Flows use the static `wordpress` connection. Live WordPress authorization and provider behavior remain unverified in these tests. [TypeScript examples](examples/provider-operations/README.md)

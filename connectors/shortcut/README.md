# Shortcut connector

The Go, Python, and TypeScript connectors support `getStory`, `searchStories`, `createStory`, `updateStory`, and `deleteStory` through Shortcut REST API v3. Search and get return only story ID, title, type, workflow state ID, and archived flag; descriptions, comments, and member details are excluded. A missing story selects `notFound`; 429, transport failures, and 5xx responses retry. Creation uses a bounded three-send fence because Shortcut does not document a server-side idempotency key. Absolute updates and deletes can safely retry.

Create an API token in [Shortcut Account Settings > API Tokens](https://app.shortcut.com/settings/account/api-tokens). Enter it in Dex Web's secret `api_token` field. The public API endpoint, request timeout, and response limit have manifest defaults. See the [official REST API v3 reference](https://developer.shortcut.com/api/rest/v3).

Runnable examples use the static `shortcut` connection. The [Go](go/examples/story-inspection/README.md), [Python](python/examples/story_inspection/README.md), and [TypeScript](typescript/examples/story-inspection/README.md) examples show how to inspect a story. The Python and TypeScript examples also search and run a disposable story through creation, renaming, and deletion. Both packages replay all Go-recorded conformance scenarios.

# X TypeScript connector

The package reads public Post ID and text with `getPost`, looks up a profile by handle with `getUser`, and retrieves a page of Posts from the last seven days with `searchRecentPosts`. The [author search Flow](examples/post-inspection/author-posts.ts) passes the handle returned by the profile lookup to the search Step. Go-recorded conformance scenarios verify exact requests, branches, retries, and outputs.

Create a Project and App in the [X Developer Console](https://console.x.com), then copy its app Bearer Token from **Keys and tokens** into Dex Web secret `access_token`. Leave `baseUrl` blank for the public endpoint. See the [connector README](../README.md) and runnable example. Live X API access remains unverified.

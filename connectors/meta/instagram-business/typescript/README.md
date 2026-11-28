# Instagram Business TypeScript connector

`listMedia` reads one cursor page of Instagram professional account media: IDs, captions, media types, timestamps, and permalinks. It uses the static `instagram-business` Dex connection with a Meta User access token. See the [connector guide](../README.md) and [runnable TypeScript Flow](examples/media-list/README.md). The package replays Go-recorded provider scenarios. Live Meta authorization remains unverified.

`getAccount` returns the public ID, username and media count. `getMedia` reads one media object and returns its ID, caption, type, timestamp and permalink. The [account media Flow](examples/media-list/account-media.ts) uses both queries with `listMedia`.

The TypeScript account model stores `mediaCount` as a JavaScript number. Counts outside the safe integer range select `invalidResponse` to prevent rounding.

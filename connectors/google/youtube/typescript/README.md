# YouTube TypeScript connector

`@superdurable/connector-google-youtube` implements all 19 YouTube operations for video search, channels, videos, categories, playlists, and playlist items. Queries accept a read-only or manage connection. Mutations require `google-oauth-manage`. Playlist creation uses bounded dispatch and reads back a request marker before a possible resend.

The [video lookup example](examples/video-lookup/README.md) uses the static `youtube-video-reader` connection. The [management example](examples/management/README.md) uses the static `youtube-management` connection.

Custom connections built with `newConnectionWithOperations` now supply the full operation set. Video statistics use `SignedInteger` so counts beyond the safe JavaScript number range retain their exact decimal representation. Use `exactIntegerJSONCodec` where Flow values contain those counts.

Run `npm ci`, `npm run check`, and `npm run test:integration` with `DEX_FLOW_SERVICE_ADDRESS` set to a running `dexcli dev` server. Local tests replay the Go provider recordings and exercise real Dex Workers with provider stand-ins. Live Google authorization remains unverified.

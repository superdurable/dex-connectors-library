# YouTube management Flows

Create a Dex Web connection named `youtube-management`. Follow the [YouTube connector authorization guide](../../../README.md), enable YouTube Data API v3, and select `google-oauth-manage` with the `youtube` scope.

Set `DEX_FLOW_SERVICE_ADDRESS` to the Dex server address. From the TypeScript package directory run `npm run example:management`. The Worker registers the [channel, video, category, and playlist Flows](operations.ts). Start `YouTubeListPlaylistsTypeScript` with `{"mine":true,"maxResults":10}` to list one page of owned playlists. Each Flow returns its successful provider result.

Run `npm run test:integration` with a running Dex server to exercise the Flows against a local provider stand-in.

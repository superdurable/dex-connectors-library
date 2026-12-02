# YouTube connector for Dex Python

The package implements all 19 YouTube operations for video search, channels, videos, categories, playlists, and playlist items. Queries accept a read-only or manage connection. Mutations require `google-oauth-manage`. Playlist creation uses bounded dispatch and reads back a request marker before a possible resend.

The [example Worker](examples/video_search/README.md) serves video search and management Flows through the static `youtube-playlist-curator` connection. The conformance suite replays Go-recorded provider requests, outputs, and retry decisions. The local integration test uses a real Dex Worker and a provider stand-in. Live Google authorization remains unverified.

Custom connections built with `new_connection_with_operations` now supply the full operation set. Use `new_connection` for the provider client or the connector mock for tests.

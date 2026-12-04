# Spotify Python connector

Version 0.3.0 implements twelve read-only Queries with typed inputs, outputs, Step factories, and mock cases.

| Resource | Queries |
| --- | --- |
| Tracks | `getTrack`, `searchTracks` |
| Artists | `getArtist`, `searchArtists`, `listArtistAlbums` |
| Albums | `getAlbum`, `searchAlbums`, `listAlbumTracks` |
| Playlists | `getPlaylist`, `searchPlaylists`, `listUserPlaylists`, `listPlaylistTracks` |

Search accepts up to 256 UTF-8 bytes and returns up to 10 results per page. Album, artist, and playlist collection reads accept up to 50 items per page. Request another page with the returned `next_offset`. A single-resource lookup checks the response ID against the requested 22-character Spotify ID. The playlist tracks Query skips unavailable items and preserves their original positions.

Try all eleven catalog operations in the [catalog example](examples/catalog/README.md). The existing [playlist tracks example](examples/playlist_tracks/README.md) runs in the same Worker.

Applications using `new_project_connection` or `new_connection` can keep their existing connection setup. Applications that manually construct a `Connection` or use `new_connection_with_operations` must now supply the eleven additional bound Queries. Use named arguments when binding individual operations. The generated `spotifymock` connection provides defaults for all twelve.

`new_project_connection` loads the static connection name and configuration from Dex project configuration. Generated OAuth wiring resolves private credentials at call time and refreshes them through the project credential store. If Spotify returns 401, the client asks the store for a replacement once. A known expired credential can be renewed. A rejected credential with no recorded expiry selects `authorizationRevoked`. The connector sends no credentials through Flow input or results. Use [the runnable example](examples/playlist_tracks/README.md) with `dexcli dev`.

Spotify 429 and 5xx responses and transport errors retry. Revoked authorization, denied access, missing playlists, provider rejection, invalid responses, and invalid local input select the matching terminal branch. A connection can be created with `Client`, a typed credential provider, and `new_connection` for custom applications. Close the client after the Worker stops. It owns and closes an injected HTTP transport.

The `addedAt` timestamp must round-trip through Python `datetime` without losing precision. A provider timestamp with nanoseconds beyond microsecond precision selects `invalidResponse`.

Run `uv run --with-editable ../../../sdkpython pytest` from this directory, and run the Go conformance recording in `../go` when fixtures change. Live Spotify OAuth and playlist access require an application configured in the [Spotify developer dashboard](https://developer.spotify.com/dashboard); they have not been verified by the checked-in tests.

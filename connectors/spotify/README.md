# Spotify Connector

Install the Go module with `go get github.com/superdurable/dex-connectors-library/connectors/spotify/go@v0.25.0`.

The Python package supports all twelve Spotify Queries through the same named OAuth connection. The catalog example reads tracks, artists, albums, and playlists. The playlist tracks example preserves the track order and pagination of an owned or collaborative playlist. [Python package and runnable examples](python/README.md)

Moved from `github.com/superdurable/dex-connectors-library/connectors/spotify`.

The Python and TypeScript packages offer `listPlaylistTracks` to Dex agent
hosts as a read-only tool.

The Go connector reads playlist metadata with `getPlaylist`, lists the authenticated user's playlists with `listUserPlaylists`, searches playlists with `searchPlaylists`, and lists one bounded page of tracks with `listPlaylistTracks`. `getPlaylist` returns the owner ID, name, description, Spotify link, visibility, and snapshot ID. The new operations are safe Queries and use the existing `playlist-read-private` grant. `searchPlaylists` accepts a nonempty text query and an optional two-letter market. Both list operations return one page with `nextOffset` for continuation. Spotify removed listing another user's playlists from development-mode apps in February 2026.

Album Queries are `getAlbum`, `listAlbumTracks`, and `searchAlbums`. They return album identity, artists, release date, track count, and attribution links; track pages contain bounded title, artist, and duration metadata. `listAlbumTracks` accepts an album ID, market, limit up to 50, and offset. `searchAlbums` accepts query text, market, limit up to 10, and offset. All three use the existing OAuth grant and repeat safely after unknown read outcomes. Spotify removed the n8n node's `getNewReleases` endpoint for development-mode apps in February 2026, so the connector does not expose it.

Artist Queries are `getArtist`, `listArtistAlbums`, and `searchArtists`. They return artist identity, genres, attribution link, and bounded album pages. `listArtistAlbums` accepts an artist ID, optional `includeGroups` from `album`, `single`, `appears_on`, and `compilation`, market, limit up to 50, and offset. `searchArtists` accepts query text, market, limit up to 10, and offset. Spotify removed the n8n node's artist top tracks endpoint in February 2026; related artists is unavailable to new and development-mode apps since November 2024.

Track Queries are `getTrack` and `searchTracks`. They return bounded title, artist, album, duration, URI, and Spotify attribution link metadata. `getTrack` accepts a track ID and optional market; `searchTracks` accepts query text, market, limit up to 10, and offset. Spotify's audio-features endpoint is unavailable to new and development-mode apps, so the n8n node's `getAudioFeatures` action is omitted.

The Spotify connector lists one bounded page of tracks from a playlist through
Spotify's official [Get Playlist Items](https://developer.spotify.com/documentation/web-api/reference/get-playlists-items)
endpoint. Spotify currently permits that endpoint only for playlists the
authenticated user owns or collaborates on; other playlists return
`accessDenied`.

`listPlaylistTracks` is a Query. It accepts a 22-character playlist ID, an
optional market, a limit from 1 through 50, and a zero-based offset. Zero limit
uses Spotify's default of 20. The result contains available tracks in playlist
order, the provider page metadata, and `nextOffset` when another page follows.
Unavailable or unexpected non-track items are omitted from `tracks` and counted
in `skippedItems`, so the next request must use `nextOffset` rather than the
number of returned tracks.

The connector requests only `playlist-read-private` through Spotify OAuth with
PKCE. The access token is resolved immediately before each provider call and
never enters Flow input, Results, receipts, logs, fixtures, or generated code.
Credentials stay in project storage. When Spotify's one-hour access token is
within five minutes of its recorded expiry, the connector refreshes it before
the call and project storage atomically preserves or replaces the returned
refresh token. Spotify [refresh tokens now expire after six
months](https://developer.spotify.com/documentation/web-api/tutorials/refreshing-tokens);
`invalid_grant` marks the connection for reauthorization. After a 401 the
connector asks once for a refresh, which project storage performs only when the
recorded expiry has passed, and then retries the request once; otherwise the
401 selects `authorizationRevoked`.

Both operations have these terminal branches; their happy paths are `found` for `getPlaylist` and `listed` for `listPlaylistTracks`:

| Branch | Meaning |
| --- | --- |
| `listed` | One bounded page was loaded. |
| `found` | Playlist metadata was loaded. |
| `authorizationRevoked` | The access token is invalid or revoked. |
| `accessDenied` | Spotify does not allow this user to read the playlist items. |
| `notFound` | Spotify did not find the playlist. |
| `providerRejected` | Spotify conclusively rejected the query. |
| `invalidResponse` | Spotify returned malformed, unsafe, or oversized data. |
| `defect` | Input, connection configuration, or connector definition is invalid. |

HTTP 429 honors Spotify's `Retry-After` seconds, with a one-minute fallback.
HTTP 5xx and transport failures use the generated bounded Dex retry policy.
Other provider outcomes are terminal branches and are never copied from raw
response bodies.

Playlist pagination is not a snapshot: edits between calls can move items.
Applications that need another page should persist their business context and
invoke another Connector Step with the returned `nextOffset`.

## Mocks

`spotifymock.New` supplies a typed connection. Its default describes playlist
`3cEYpjA9oz9GiPac4AsH4n` with five items across three offset pages of size
two. Each page has one available track; the first two also skip an unavailable
item. Script other playlist IDs, offsets, or page sizes explicitly. Named cases model a
revoked grant, inaccessible or missing playlist, and rejected query.

The [runnable mock integration test](go/examples/playlist-tracks/flow/workflow_mock_integration_test.go)
uses the connection on a real Dex Worker:

```go
mock := spotifymock.New(t, ConnectionName)
flow := NewFlow(mock.Connection())
client := startPlaylistWorker(t, flow)
input := Input{PlaylistID: "3cEYpjA9oz9GiPac4AsH4n", Limit: 2}
result := runPlaylistFlow(t, client, flow, fmt.Sprintf("spotify-playlist-mock-%d", time.Now().UnixNano()), input)
require.Equal(t, dex.FlowCompleted, result.Status, "Flow failed: %s", result.ErrorMessage)
```

The result deliberately excludes preview audio and artwork. Track, artist, and
album metadata includes Spotify URLs for attribution. Applications displaying
the data must follow Spotify's
[Design and Branding Guidelines](https://developer.spotify.com/documentation/design)
and [Developer Policy](https://developer.spotify.com/policy), including links
back to Spotify and the restrictions on downloads and AI training.

The [playlist-tracks example](go/examples/playlist-tracks/README.md) is a runnable
FDG 2.0 Start Flow that lists one page and displays it in Dex Web. Its
[`main.go`](go/examples/playlist-tracks/main.go) loads the project configuration
that Dex Web or Superverse Studio writes and opens the connection by name:

```go
project, err := projectconfig.LoadFromEnvironment(ctx)
if err != nil {
	return err
}
connection, err := spotify.NewProjectConnection(project, playlisttracks.ConnectionName)
if err != nil {
	return err
}
```

`LoadFromEnvironment` reads the `DEX_PROJECT_*` environment described in
[project configuration](../../sdkgo/projectconfig/README.md).

## Test

```bash
GOWORK=off go test -race ./...
GOWORK=off go vet ./...
```

Run the real Dex example integration against the repository's development
server:

```bash
DEX_FLOW_SERVICE_ADDRESS=127.0.0.1:8801 \
  GOWORK=off go test -tags=integration ./examples/playlist-tracks/... -count=1 -v
```

An opt-in live test requires a dedicated OAuth token with exactly
`playlist-read-private` and an owned or collaborative playlist:

```bash
GOWORK=off \
  SPOTIFY_CONNECTOR_TEST_TOKEN=... \
  SPOTIFY_CONNECTOR_TEST_PLAYLIST_ID=... \
  go test -tags=live ./... -count=1 -v
```

## TypeScript

The TypeScript package implements all twelve catalog and playlist Queries. One Worker serves the catalog lookup and playlist tracks examples through the static `spotify-playlist-reader` connection. Its conformance suite compares every Query with Go's requests, typed results, branches, and retries. [TypeScript package and examples](typescript/README.md)

## Java

The Java package exposes all twelve catalog and playlist Queries. Each Query has a runnable Flow using the same `spotify-playlist-reader` connection. [Java package and Worker examples](java/README.md)

## Rust

The Rust package exposes all twelve Queries. Each example reads through the named OAuth connection and returns a typed result to the Flow. [Rust package and examples](rust/README.md)

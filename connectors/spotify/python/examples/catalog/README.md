# Spotify catalog queries

The `SpotifyCatalogPython` Flow looks up or searches tracks, artists, albums, and playlists for an authorized Spotify account. It returns one typed catalog object or one page of results. The same Worker also serves `SpotifyPlaylistTracksPython`.

1. Start `dexcli dev -open=false` and set `DEX_FLOW_SERVICE_ADDRESS` to its Dex service address.
2. Configure `spotify-playlist-reader` in Dex Web Connections. Open the Spotify developer dashboard, select the application, enable Web API, and register the exact redirect URI shown by Dex Web. Authorize the Spotify account with `playlist-read-private` for its private playlists.
3. From the Python package directory, start the Worker using `uv run python -m examples.playlist_tracks.main`. Start the catalog Flow in Dex Web with one of the operation names below.

| Operation | Flow inputs beyond `operation` |
| --- | --- |
| `getTrack`, `getAlbum` | `resource_id` and optional `market` |
| `getArtist`, `getPlaylist` | `resource_id` |
| `searchTracks`, `searchArtists`, `searchAlbums`, `searchPlaylists` | `query`, optional `market`, `limit`, `offset` |
| `listAlbumTracks` | `resource_id`, optional `market`, `limit`, `offset` |
| `listArtistAlbums` | `resource_id`, optional `market`, `limit`, `offset`, `include_groups` |
| `listUserPlaylists` | Optional `limit`, `offset` |

Use the 22-character ID from the Spotify resource URL. Each Flow executes one read and completes on its happy-path branch. A selected unwired branch fails the Flow.

Generate the FDG 2.0 graph and run the example integrations from the Python package directory.

```sh
uv sync --frozen
dexcli visualize examples/catalog/flow.py --language python --python .venv/bin/python --schema-version 2.0 --lint app --json --open=false --out /tmp/spotify-catalog
uv run pytest -q examples/catalog/integration_test.py examples/playlist_tracks/integration_test.py
```

The catalog integration runs every query through a real Dex Worker. It compares the completed Flow output to the corresponding Go recording and checks that a transient track-search failure triggers a second provider request.

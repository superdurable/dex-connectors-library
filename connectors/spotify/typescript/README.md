# Spotify TypeScript connector

Version 0.3.0 of `@superdurable/connector-spotify` supports all twelve read-only Spotify Queries.

| Resource | Operations |
| --- | --- |
| Tracks | `getTrack`, `searchTracks` |
| Artists | `getArtist`, `searchArtists`, `listArtistAlbums` |
| Albums | `getAlbum`, `searchAlbums`, `listAlbumTracks` |
| Playlists | `getPlaylist`, `searchPlaylists`, `listUserPlaylists`, `listPlaylistTracks` |

The operation-specific Step factories use the `found` or `listed` branch for successful reads. The catalog example stores and returns one result for each requested lookup, list, or search. [Catalog Flow](examples/catalog/README.md)

**Upgrading from 0.2.0.** Clients using `newProjectConnection` or `newConnection` receive all twelve implementations automatically. Custom operation bundles that implement the full `Operations` interface must supply the additional Queries. Page totals, positions, and track counts use `SignedInteger`. Safe integers remain JavaScript numbers. Larger values retain their original decimal token. Use the exported `exactIntegerJSONCodec` when reading a Query result or storing it in an Attribute. The playlist example uses it for both the completion Step and result Attribute. [Playlist example](examples/playlist-tracks/flow/workflow.ts)

Configure the connection in Dex Web with a Spotify developer application from [Spotify for Developers](https://developer.spotify.com/dashboard). In the app's Settings, register Dex Web's displayed redirect URI and enable Web API access. Authorize the `playlist-read-private` scope. Dex stores and refreshes the OAuth access token; the client secret is optional for PKCE applications. Spotify's public Web API base URL, 15 second request timeout, and 4 MiB response limit are defaults. Change them only when the connection requires another compatible endpoint or a tighter request bound.

To run the checked-in example, start `dexcli dev -open=false` and configure the named connection in Dex Web. Then run `npm run example:list` to start its Worker and `npm run example:list:start -- examples/playlist-tracks/input.example.json` in another terminal. Set `DEX_FLOW_SERVICE_ADDRESS` when Dex runs on a nondefault address. The example's [Flow](examples/playlist-tracks/flow/workflow.ts) stores only bounded track metadata; its token stays in the connection.

Run `npm run check` for package tests and static checks. Run `DEX_FLOW_SERVICE_ADDRESS=<host:port> npm run test:integration` with a running Dex dev server for both Worker and Client tests. They check exact provider outputs, retries, persisted Attributes, and unwired failures with synthetic Spotify responses.

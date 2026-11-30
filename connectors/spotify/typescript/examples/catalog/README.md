# Spotify catalog queries

The `SpotifyCatalogTypeScript` Flow runs one Spotify search, single-resource lookup, or collection read. It persists the result in `spotify-catalog-result` and returns it. The same Worker runs the playlist tracks Flow.

1. Start `dexcli dev -open=false`. Set `DEX_FLOW_SERVICE_ADDRESS` to the displayed Dex server address.
2. Create a connection named `spotify-playlist-reader` in Dex Web. Follow the Spotify authorization guide to enable Web API, register the redirect URI, and authorize the account.
3. From the TypeScript package directory, run `npm ci` and `npm run example:list`. Start `SpotifyCatalogTypeScript` in Dex Web with a query from the table.

| Operation | Flow input |
| --- | --- |
| `getTrack`, `getAlbum` | `resourceId` and optional `market` |
| `getArtist`, `getPlaylist` | `resourceId` |
| `searchTracks`, `searchArtists`, `searchAlbums`, `searchPlaylists` | `query`, optional `market`, `limit`, and `offset` |
| `listAlbumTracks` | `resourceId`, optional `market`, `limit`, and `offset` |
| `listArtistAlbums` | `resourceId`, optional `market`, `limit`, `offset`, and `includeGroups` |
| `listUserPlaylists` | Optional `limit` and `offset` |

Use the 22-character ID from the Spotify URL. Search returns up to ten results per page. Other collection reads accept up to fifty. An unwired failure branch fails the Flow.

Run `npm run test:integration` against the local Dex service to test all queries and a transient provider failure. The test compares the output of each completed Flow and its stored Attribute against the Go recording, including totals above JavaScript's safe integer range.

To generate the strict FDG 2.0 graph, run the following from a consuming project with the package installed and this example copied to `examples/catalog`. Dex CLI reads the packaged connector descriptor from `node_modules`.

```sh
dexcli visualize examples/catalog/flow/workflow.ts --language typescript --schema-version 2.0 --lint app --json --open=false --out /tmp/spotify-catalog-typescript
```

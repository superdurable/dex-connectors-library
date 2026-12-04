# Photo search example

`main.ts` starts a Worker for `UnsplashTypeScriptPhotoSearch` with the static `unsplash` Dex Web connection. Configure an Unsplash Access Key in Dex Web Connections, run `npm run example:photo-search`, and start the Flow with `{"query":"office","perPage":5}`. Its output is a page of public hotlink and attribution URLs.

`integration.ts` runs the same Flow against a provider stand-in and a real Dex Worker and Client. Start `dexcli dev` on free ports in 30200–30299, set `DEX_FLOW_SERVICE_ADDRESS` to its gRPC address, then run `npm run integration:photo-search`. The stand-in binds an OS assigned free port. This verifies Dex retry and branch routing; live Unsplash behavior remains unverified.

## Resource and tracking Flows

Start a Flow with the matching generated input. The Go-recorded fixtures contain sample inputs for each operation. [Provider scenarios](../../../../../conformance/connectors/unsplash/scenarios.json)

| Flow | Input type |
| --- | --- |
| `UnsplashListPhotosTypeScript` | `ListPhotosInput` |
| `UnsplashGetRandomPhotoTypeScript` | `GetRandomPhotoInput` |
| `UnsplashSearchCollectionsTypeScript` | `SearchCollectionsInput` |
| `UnsplashListCollectionsTypeScript` | `ListCollectionsInput` |
| `UnsplashGetCollectionTypeScript` | `GetCollectionInput` |
| `UnsplashListCollectionPhotosTypeScript` | `ListCollectionPhotosInput` |
| `UnsplashGetUserTypeScript` | `GetUserInput` |
| `UnsplashListUserPhotosTypeScript` | `ListUserPhotosInput` |
| `UnsplashSearchUsersTypeScript` | `SearchUsersInput` |
| `UnsplashListTopicsTypeScript` | `ListTopicsInput` |
| `UnsplashGetTopicTypeScript` | `GetTopicInput` |
| `UnsplashListTopicPhotosTypeScript` | `ListTopicPhotosInput` |
| `UnsplashTrackPhotoDownloadTypeScript` | `TrackPhotoDownloadInput` |

Generate a strict download tracking graph from the package directory. Replace the Flow name to check another operation.

```bash
dexcli visualize examples/photo-search/operations.ts --flow UnsplashTrackPhotoDownloadTypeScript --schema-version 2.0 --lint app --json --out /tmp/unsplash-tracking-fdg --open=false
```

Set `DEX_FLOW_SERVICE_ADDRESS` to a local Dex server and run `npm run test:integration`. The test runs each new Flow against Go-recorded provider responses and verifies that tracking retries after a 503. Live Unsplash authorization and provider behavior remain unverified.

# Unsplash Python examples

Run `uv run python -m examples.photo_search.worker` from the package directory. The Worker binds the static `unsplash` connection and also registers the photo search Flow.

## Resource and tracking Flows

Start a Flow with the matching generated input. The Go-recorded fixtures contain sample inputs for each operation. [Provider scenarios](../../../../../conformance/connectors/unsplash/scenarios.json)

| Flow | Input type |
| --- | --- |
| `UnsplashListPhotosPython` | `ListPhotosInput` |
| `UnsplashGetRandomPhotoPython` | `GetRandomPhotoInput` |
| `UnsplashSearchCollectionsPython` | `SearchCollectionsInput` |
| `UnsplashListCollectionsPython` | `ListCollectionsInput` |
| `UnsplashGetCollectionPython` | `GetCollectionInput` |
| `UnsplashListCollectionPhotosPython` | `ListCollectionPhotosInput` |
| `UnsplashGetUserPython` | `GetUserInput` |
| `UnsplashListUserPhotosPython` | `ListUserPhotosInput` |
| `UnsplashSearchUsersPython` | `SearchUsersInput` |
| `UnsplashListTopicsPython` | `ListTopicsInput` |
| `UnsplashGetTopicPython` | `GetTopicInput` |
| `UnsplashListTopicPhotosPython` | `ListTopicPhotosInput` |
| `UnsplashTrackPhotoDownloadPython` | `TrackPhotoDownloadInput` |

Generate a strict download tracking graph from the package directory. Replace the Flow name to check another operation.

```bash
dexcli visualize examples/photo_search/operations.py --flow UnsplashTrackPhotoDownloadPython --python .venv/bin/python --schema-version 2.0 --lint app --json --out /tmp/unsplash-tracking-fdg --open=false
```

Set `DEX_FLOW_SERVICE_ADDRESS` to a local Dex server and run `uv run pytest examples/photo_search/integration_test.py`. The test runs each new Flow against Go-recorded provider responses and verifies that tracking retries after a 503. Live Unsplash authorization and provider behavior remain unverified.

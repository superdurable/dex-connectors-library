# Spotify connector for Java

The Worker registers twelve Flows that read tracks, artists, albums, and playlists. For a single record, the album lookup shows how to construct a typed Query Step and return its result. For pagination, the playlist tracks Flow returns one page, including skipped-item counts and the offset for the next request. [Worker](examples/io/superdurable/dexconnectors/spotify/SpotifyWorker.java) · [Album lookup](examples/io/superdurable/dexconnectors/spotify/GetAlbumFlow.java) · [Playlist tracks](examples/io/superdurable/dexconnectors/spotify/ListPlaylistTracksFlow.java)

Configure the project connection named `spotify-playlist-reader` in Dex Web and authorize the `playlist-read-private` scope. The Worker reads the project configuration from its environment. When Spotify rejects an expired access token, the connection can refresh it and retry the Query once. [Spotify authorization and configuration](../README.md)

From this directory, build the package and run its Go-recorded provider scenarios and OAuth tests. With a local Dex dev server running, the Worker integration test exercises all twelve Flows against a simulated Spotify endpoint.

```sh
./gradlew --include-build ../../../sdkjava build
DEX_FLOW_SERVICE_ADDRESS=127.0.0.1:8801 ./gradlew --include-build ../../../sdkjava dexDevTest
```

To run the examples with your authorized project, start the Worker from the same directory.

```sh
./gradlew --include-build ../../../sdkjava spotifyWorker
```

Generate the twelve Flow Definition Graphs with the Dex CLI.

```sh
for flow in examples/io/superdurable/dexconnectors/spotify/*Flow.java; do
  name=$(basename "$flow" .java)
  dexcli visualize "$flow" --language java --schema-version 2.0 --lint app \
    --open=false --json --out "/tmp/spotify-java-$name" || exit 1
done
```

The Java analyzer reports `step_type_unresolved` for the shared SDK Query Step and `unreachable_step` for its result Step. The exported graphs omit the connection uses. The Worker integration test checks that each Query reaches its result Step at execution time.

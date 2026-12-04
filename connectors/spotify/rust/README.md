# Spotify connector for Rust

The crate exposes twelve typed Queries covering tracks, artists, albums, and playlists. Each example registers one Flow. The album lookup takes a Spotify album ID and optional market. The playlist track list preserves item order, counts skipped items and returns the next offset when another page is available. [Album lookup](examples/get_album.rs) · [Playlist tracks](examples/list_playlist_tracks.rs) · [All examples](examples)

Create the project connection named `spotify-playlist-reader` and authorize it with the `playlist-read-private` scope. Each Worker opens the connection from the Dex project environment. Its credential provider resolves the current access token before a read and persists replacement credentials after renewal. [Spotify connection setup](../README.md)

From this directory, run a Worker in the authorized project environment.

```sh
cargo run --example get_album
```

Run the Go-recorded provider scenarios and OAuth agreement tests. The example tests also require a Dex dev server. They run each Flow through a Worker with a simulated Spotify API.

```sh
cargo test --locked --tests
DEX_FLOW_SERVICE_ADDRESS=127.0.0.1:8801 cargo test --locked --examples
```

For a checkout using the matching repository SDK, Cargo accepts the option `--config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"'` on these commands.

Generate the Flow Definition Graphs with the Dex CLI.

```sh
for flow in examples/*.rs; do
  name=$(basename "$flow" .rs)
  dexcli visualize "$flow" --language rust --schema-version 2.0 --lint app \
    --open=false --json --out "/tmp/spotify-rust-$name" || exit 1
done
```

The Rust analyzer reports `step_type_unresolved` for the SDK Query Step. The exported graph omits the connection use and the edge to the result Step. Each example's Worker test checks the returned result through that edge.

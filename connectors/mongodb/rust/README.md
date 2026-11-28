# MongoDB connector for Rust

Bind the two native MongoDB queries with `Client::find_documents` and `Client::aggregate_documents`. The operation-specific Step factories are `new_find_documents_step` and `new_aggregate_documents_step`. Both resolve the saved URI per attempt and return canonical Extended JSON. The [connector guide](../README.md) describes read bounds and the allowed pipeline stages.

The [find](examples/find_documents.rs) and [aggregation](examples/aggregate_documents.rs) Workers load the static `mongodb` connection from a Dex project. With the read-only connection configured and `DEX_FLOW_SERVICE_ADDRESS` set, run `cargo run --example find_documents` or `cargo run --example aggregate_documents`. Start the corresponding Flow with the collection and status to select. The aggregation returns a document count for that status.

Generate the strict Flow definitions from the runnable sources.

```sh
for flow in examples/*.rs; do
  dexcli visualize "$flow" --language rust --schema-version 2.0 --lint app --open=false --json --out "/tmp/$(basename "$flow" .rs)"
done
```

The analyzer reports the external SDK `QueryStep` as unresolved and its completion Step as unreachable. The real Worker tests verify the transition.

Run `cargo test --locked` for offline provider checks. Set `MONGODB_CONNECTOR_TEST_URI` to a disposable MongoDB service and run `cargo test --locked --test document_queries -- --ignored` for native wire coverage. With Dex and MongoDB running, `cargo test --locked --examples -- --ignored` starts both Workers and reads their results. These integration tests seed and remove collections in `connector_test`.

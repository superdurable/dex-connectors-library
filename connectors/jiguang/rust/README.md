# Jiguang JPush Rust connector

Read the application tag names in provider order. The [example Flow](examples/list_application_tags.rs) uses the static `jiguang` connection and completes on `listed`.

Configure the `jiguang` connection in Dex Web and pass the project environment to the Worker. See the [connection guide](../README.md) for the required credentials.

From this directory, set `DEX_FLOW_SERVICE_ADDRESS` to a running Dex service and run `cargo run --example list_application_tags`. Start `RustJiguangListApplicationTags` with input `{}`.

Run `cargo test --locked --all-targets` to replay provider responses and verify the example across a Dex retry.

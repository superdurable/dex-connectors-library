# Dedao Rust connector

Read the status of an existing note-save task. The [example Flow](examples/get_note_task_status.rs) uses the static `dedao` connection and completes on `found`.

Configure the `dedao` connection in Dex Web and pass the project environment to the Worker. See the [connection guide](../README.md) for the required credentials.

From this directory, set `DEX_FLOW_SERVICE_ADDRESS` to a running Dex service and run `cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' run --example get_note_task_status`. Start `RustDedaoGetNoteTaskStatus` with input `{"taskID":"69c3995e99f5a67e"}`.

Run `cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' test --locked --all-targets` from this checkout to replay provider responses and verify the example across a Dex retry.

Generate the FDG 2.0 example graph from this directory with `dexcli visualize examples/get_note_task_status.rs --language rust --schema-version 2.0 --lint app --json --out /tmp/dedao-rust-task --open=false`. The source visualizer emits warnings for the SDK Query Step and its completion edge. The integration test exercises that transition on Dex.

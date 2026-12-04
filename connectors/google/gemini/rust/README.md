# Gemini connector for Rust

The package implements all five Gemini operations. The [generation Worker](examples/generate_summary.rs) serves `RustGeminiSummarize` on the `gemini-api` connection. With the project environment configured, run `cargo run --example generate_summary` and start the Flow with a string. It uses the connection model and returns the first candidate’s visible text. Generation may incur charges on each provider attempt.

The File Search Queries list one page of stores and read a store by resource name. Bind a named Gemini project connection with `Client::from_project`. The client resolves the API key on each provider call.

The [example Worker](examples/inspect_store.rs) serves `RustInspectGeminiFileSearchStore` on the `gemini-api` connection. Run `cargo run --example inspect_store` with the Dex project environment and `DEX_FLOW_SERVICE_ADDRESS` configured. The Flow takes a page size and optional page token, then returns the first store's metadata. An empty page completes with a null result.

The [temporary-store Worker](examples/temporary_store.rs) creates an empty File Search store and deletes that specific resource. Run `cargo run --example temporary_store` with the same project environment. Start `RustTemporaryGeminiFileSearchStore` with a display name and optional embedding model. The Flow returns the deleted resource name. Creation uses the manifest send cap and reads back a checkpointed provider ID when available.

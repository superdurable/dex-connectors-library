# Gemini connector for Rust

The File Search Queries list one page of stores and read a store by resource name. Bind a named Gemini project connection with `Client::from_project`. The client resolves the API key on each provider call.

The [example Worker](examples/inspect_store.rs) serves `RustInspectGeminiFileSearchStore` on the `gemini-api` connection. Run `cargo run --example inspect_store` with the Dex project environment and `DEX_FLOW_SERVICE_ADDRESS` configured. The Flow takes a page size and optional page token, then returns the first store's metadata. An empty page completes with a null result.

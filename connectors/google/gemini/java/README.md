# Gemini connector for Java

The package implements all five Gemini operations. The [generation Flow](examples/io/superdurable/dexconnectors/gemini/GenerateSummaryFlow.java), `JavaGeminiGenerateSummary`, takes a string and returns a one-sentence summary using the connection’s configured model. Each generation attempt can incur provider charges. The example Worker loads the `gemini-api` connection from the Dex project and resolves its API key for each request.

With the Dex project environment configured, run `./gradlew --include-build ../../../../sdkjava geminiWorker` in this directory. Start `JavaGeminiListFileSearchStores` with a page size and optional page token. Pass a returned store name to `JavaGeminiGetFileSearchStore` to retrieve its metadata.

The same Worker serves [JavaTemporaryGeminiFileSearchStore](examples/io/superdurable/dexconnectors/gemini/TemporaryStoreFlow.java). Start it with a display name and optional embedding model. It creates an empty store and deletes that specific resource, returning the name after confirmation. The creation Step enforces its configured send cap and reads back a checkpointed store ID when available.

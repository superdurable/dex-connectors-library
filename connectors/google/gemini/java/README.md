# Gemini connector for Java

The package provides typed Dex Query Steps for listing a page of File Search stores and reading a store by its resource name. The example Worker loads the `gemini-api` connection from the Dex project and resolves its API key for each request.

With the Dex project environment configured, run `./gradlew --include-build ../../../../sdkjava geminiWorker` in this directory. Start `JavaGeminiListFileSearchStores` with a page size and optional page token. Pass a returned store name to `JavaGeminiGetFileSearchStore` to retrieve its metadata.

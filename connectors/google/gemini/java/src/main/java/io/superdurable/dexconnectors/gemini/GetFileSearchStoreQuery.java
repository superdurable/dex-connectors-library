// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.gemini;

import com.fasterxml.jackson.databind.JsonNode;
import java.io.IOException;

final class GetFileSearchStoreQuery
    extends FileSearchQuery<GetFileSearchStoreInput, FileSearchStore> {
  GetFileSearchStoreQuery(GeminiClient client) {
    super(client, "getFileSearchStore", "found");
  }

  @Override
  String path(GetFileSearchStoreInput input) {
    return NAME.matcher(input.name).matches() ? "/" + input.name : null;
  }

  @Override
  FileSearchStore empty() {
    return new FileSearchStore("", "", "", "");
  }

  @Override
  boolean supportsNotFound() {
    return true;
  }

  @Override
  FileSearchStore decode(JsonNode value, GetFileSearchStoreInput input) throws IOException {
    FileSearchStore store = store(value);
    if (!store.name.equals(input.name)) throw new IOException("Gemini returned a different store");
    return store;
  }
}

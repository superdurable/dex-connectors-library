// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.gemini;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttp;
import java.io.IOException;
import java.util.*;

final class ListFileSearchStoresQuery
    extends FileSearchQuery<ListFileSearchStoresInput, FileSearchStoresPage> {
  ListFileSearchStoresQuery(GeminiClient client) {
    super(client, "listFileSearchStores", "listed");
  }

  @Override
  String path(ListFileSearchStoresInput input) {
    if (input.pageSize < 0 || input.pageSize > 20 || !validToken(input.pageToken)) return null;
    Map<String, List<String>> params = new TreeMap<>();
    if (input.pageSize > 0)
      params.put("pageSize", Collections.singletonList(Long.toString(input.pageSize)));
    if (!input.pageToken.isEmpty())
      params.put("pageToken", Collections.singletonList(input.pageToken));
    return "/fileSearchStores"
        + (params.isEmpty() ? "" : "?" + ProviderHttp.encodeQueryValues(params));
  }

  @Override
  FileSearchStoresPage empty() {
    return new FileSearchStoresPage(Collections.emptyList(), "");
  }

  @Override
  FileSearchStoresPage decode(JsonNode page, ListFileSearchStoresInput input) throws IOException {
    String token = text(page, "nextPageToken");
    if (!validToken(token)) throw new IOException("Invalid page token");
    JsonNode stores = page.path("fileSearchStores");
    if (!stores.isArray() && !stores.isMissingNode() && !stores.isNull())
      throw new IOException("Invalid store page");
    List<FileSearchStore> items = new ArrayList<>();
    for (JsonNode item : stores) items.add(store(item));
    return new FileSearchStoresPage(items, token);
  }
}

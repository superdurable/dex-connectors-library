// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.gemini;

import com.fasterxml.jackson.annotation.*;
import java.util.*;

/** One page in provider order. */
public final class FileSearchStoresPage {
  /** Stores in this page. */
  public final List<FileSearchStore> fileSearchStores;

  /** Continuation token, or blank on the last page. */
  @JsonInclude(JsonInclude.Include.NON_EMPTY)
  public final String nextPageToken;

  /** Construct the typed FileSearchStoresPage value. */
  @JsonCreator
  public FileSearchStoresPage(
      @JsonProperty("fileSearchStores") List<FileSearchStore> fileSearchStores,
      @JsonProperty("nextPageToken") String nextPageToken) {
    this.fileSearchStores =
        Collections.unmodifiableList(
            new ArrayList<>(fileSearchStores == null ? Collections.emptyList() : fileSearchStores));
    this.nextPageToken = nextPageToken == null ? "" : nextPageToken;
  }
}

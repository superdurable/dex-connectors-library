// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.elasticsearch;

import com.fasterxml.jackson.annotation.*;
import java.util.*;

/** Input to the SearchDocuments operation. */
public final class SearchDocumentsInput {
  /** Concrete lowercase index name. */
  public final String index;

  /** Lucene query string, at most 4096 bytes. */
  public final String query;

  /** Maximum hits from 1 through 100. Zero selects ten. */
  @JsonInclude(JsonInclude.Include.NON_DEFAULT)
  public final long size;

  /** Zero-based offset in the 10000-hit window. */
  @JsonInclude(JsonInclude.Include.NON_DEFAULT)
  public final long from;

  /** Construct the typed SearchDocumentsInput value. */
  @JsonCreator
  public SearchDocumentsInput(
      @JsonProperty("index") String index,
      @JsonProperty("query") String query,
      @JsonProperty("size") long size,
      @JsonProperty("from") long from) {
    this.index = index == null ? "" : index;
    this.query = query == null ? "" : query;
    this.size = size;
    this.from = from;
  }

  static SearchDocumentsInput empty() {
    return new SearchDocumentsInput(null, null, 0, 0);
  }
}

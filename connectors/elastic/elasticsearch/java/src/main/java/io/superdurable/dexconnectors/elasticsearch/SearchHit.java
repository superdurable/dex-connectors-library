// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.elasticsearch;

import com.fasterxml.jackson.annotation.*;
import com.fasterxml.jackson.databind.JsonNode;
import java.util.*;

/** One search match. */
public final class SearchHit {
  /** Index that owns the matched document. */
  public final String index;

  /** Matched document ID. */
  public final String id;

  /** Optional relevance score. */
  @JsonInclude(JsonInclude.Include.NON_NULL)
  public final Double score;

  /** Source JSON returned by the search. */
  public final JsonNode source;

  /** Construct the typed SearchHit value. */
  @JsonCreator
  public SearchHit(
      @JsonProperty("index") String index,
      @JsonProperty("id") String id,
      @JsonProperty("score") Double score,
      @JsonProperty("source") JsonNode source) {
    this.index = index == null ? "" : index;
    this.id = id == null ? "" : id;
    this.score = score;
    this.source = source;
  }

  static SearchHit empty() {
    return new SearchHit(null, null, null, null);
  }
}

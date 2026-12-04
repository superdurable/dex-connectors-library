// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.elasticsearch;

import com.fasterxml.jackson.annotation.*;
import java.util.*;

/** One complete page of search results. */
public final class SearchPage {
  /** Reported total hit count. */
  public final long total;

  /** Exact count (eq) or lower bound (gte). */
  public final String relation;

  /** Hits in provider order. An empty page contains an empty list. */
  public final List<SearchHit> hits;

  /** Construct the typed SearchPage value. */
  @JsonCreator
  public SearchPage(
      @JsonProperty("total") long total,
      @JsonProperty("relation") String relation,
      @JsonProperty("hits") List<SearchHit> hits) {
    this.total = total;
    this.relation = relation == null ? "" : relation;
    this.hits = hits == null ? Collections.emptyList() : hits;
  }

  static SearchPage empty() {
    return new SearchPage(0, null, null);
  }
}

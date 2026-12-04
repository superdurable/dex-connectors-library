// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.gemini;

import com.fasterxml.jackson.annotation.*;

/** One bounded page request. */
public final class ListFileSearchStoresInput {
  /** Page size from 1 to 20, or zero for the provider default. */
  @JsonInclude(JsonInclude.Include.NON_DEFAULT)
  public final long pageSize;

  /** Opaque continuation token. Blank starts the first page. */
  @JsonInclude(JsonInclude.Include.NON_EMPTY)
  public final String pageToken;

  /** Construct the typed ListFileSearchStoresInput value. */
  @JsonCreator
  public ListFileSearchStoresInput(
      @JsonProperty("pageSize") long pageSize, @JsonProperty("pageToken") String pageToken) {
    this.pageSize = pageSize;
    this.pageToken = pageToken == null ? "" : pageToken;
  }
}

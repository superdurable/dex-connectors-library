// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.kingsoftcloud;

import com.fasterxml.jackson.annotation.*;

/** User page request. */
public final class ListUsersInput {
  /** Opaque marker from a previous page, or blank to start. */
  public final String marker;

  /** Requested page size from one to 100. Zero selects 100. */
  public final long maxItems;

  /** Construct the IAM user page request. */
  @JsonCreator
  public ListUsersInput(
      @JsonProperty("marker") String marker, @JsonProperty("maxItems") long maxItems) {
    this.marker = marker;
    this.maxItems = maxItems;
  }
}

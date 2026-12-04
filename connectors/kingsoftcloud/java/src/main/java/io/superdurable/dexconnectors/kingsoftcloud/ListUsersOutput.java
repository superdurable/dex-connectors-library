// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.kingsoftcloud;

import com.fasterxml.jackson.annotation.*;

/** User listing. */
public final class ListUsersOutput {
  /** Returned identities in provider order. */
  public final java.util.List<IAMUser> users;

  /** Whether another page is available. */
  public final boolean hasMore;

  /** Continuation marker, or empty for the last page. */
  public final String nextMarker;

  /** Construct the IAM user listing. */
  @JsonCreator
  public ListUsersOutput(
      @JsonProperty("users") java.util.List<IAMUser> users,
      @JsonProperty("hasMore") boolean hasMore,
      @JsonProperty("nextMarker") String nextMarker) {
    this.users = users;
    this.hasMore = hasMore;
    this.nextMarker = nextMarker;
  }
}

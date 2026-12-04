// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.deel;

import com.fasterxml.jackson.annotation.*;
import java.util.*;

/** TerminationReasonPage is one page of standard reasons. */
public final class TerminationReasonPage {
  /** Reasons contains this page, possibly empty. */
  public final List<TerminationReason> reasons;

  /** NextCursor is blank when there are no further pages. */
  public final String nextCursor;

  /** Construct the typed TerminationReasonPage value. */
  @JsonCreator
  public TerminationReasonPage(
      @JsonProperty("reasons") List<TerminationReason> reasons,
      @JsonProperty("nextCursor") String nextCursor) {
    this.reasons = reasons == null ? Collections.emptyList() : reasons;
    this.nextCursor = nextCursor == null ? "" : nextCursor;
  }

  static TerminationReasonPage empty() {
    return new TerminationReasonPage(null, null);
  }
}

// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.deel;

import com.fasterxml.jackson.annotation.*;
import java.util.*;

/** ListTerminationReasonsInput selects one page of standard reasons. */
public final class ListTerminationReasonsInput {
  /** Cursor is the previous page's opaque cursor; blank starts at the first page. */
  @JsonInclude(JsonInclude.Include.NON_DEFAULT)
  public final String cursor;

  /** Limit is 1 through 100; zero uses Deel's default of 20. */
  @JsonInclude(JsonInclude.Include.NON_DEFAULT)
  public final long limit;

  /** Construct the typed ListTerminationReasonsInput value. */
  @JsonCreator
  public ListTerminationReasonsInput(
      @JsonProperty("cursor") String cursor, @JsonProperty("limit") long limit) {
    this.cursor = cursor == null ? "" : cursor;
    this.limit = limit;
  }
}

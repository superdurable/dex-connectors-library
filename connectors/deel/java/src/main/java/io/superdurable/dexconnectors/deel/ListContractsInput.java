// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.deel;

import com.fasterxml.jackson.annotation.*;
import java.util.*;

/** ListContractsInput selects one page of visible contracts. */
public final class ListContractsInput {
  /** AfterCursor is the previous page's opaque cursor; blank starts at the first page. */
  @JsonInclude(JsonInclude.Include.NON_DEFAULT)
  public final String afterCursor;

  /** Limit is 1 through 100; zero uses Deel's default of 50. */
  @JsonInclude(JsonInclude.Include.NON_DEFAULT)
  public final long limit;

  /** Construct the typed ListContractsInput value. */
  @JsonCreator
  public ListContractsInput(
      @JsonProperty("afterCursor") String afterCursor, @JsonProperty("limit") long limit) {
    this.afterCursor = afterCursor == null ? "" : afterCursor;
    this.limit = limit;
  }
}

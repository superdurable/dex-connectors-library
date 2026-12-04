// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.airtable;

import com.fasterxml.jackson.annotation.*;
import java.util.*;

/** Order records by one field. */
public final class RecordSort {
  /** Field name or ID. */
  public final String field;

  /** Ascending by default, or explicitly asc or desc. */
  @JsonInclude(JsonInclude.Include.NON_EMPTY)
  public final String direction;

  /** Construct the typed Airtable value. */
  @JsonCreator
  public RecordSort(
      @JsonProperty("field") String field, @JsonProperty("direction") String direction) {
    this.field = field == null ? "" : field;
    this.direction = direction == null ? "" : direction;
  }
}

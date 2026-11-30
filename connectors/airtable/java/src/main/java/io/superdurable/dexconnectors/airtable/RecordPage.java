// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.airtable;

import com.fasterxml.jackson.annotation.*;
import java.util.*;

/** An ordered page of Airtable records. */
public final class RecordPage {
  /** Records in provider order. */
  public final List<Record> records;

  /** Continuation cursor, empty on the final page. */
  @JsonInclude(JsonInclude.Include.NON_EMPTY)
  public final String offset;

  /** Exact filter submitted to Airtable. */
  @JsonInclude(JsonInclude.Include.NON_EMPTY)
  public final String filterFormula;

  /** Construct the typed Airtable value. */
  @JsonCreator
  public RecordPage(
      @JsonProperty("records") List<Record> records,
      @JsonProperty("offset") String offset,
      @JsonProperty("filterFormula") String filterFormula) {
    this.records = records == null ? Collections.emptyList() : records;
    this.offset = offset == null ? "" : offset;
    this.filterFormula = filterFormula == null ? "" : filterFormula;
  }
}

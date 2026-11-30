// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.airtable;

import com.fasterxml.jackson.annotation.*;
import java.util.*;

/** Select one filtered, ordered page of records. */
public final class ListRecordsInput {
  /** Stable base ID. */
  public final String baseId;

  /** Table ID or literal table name. */
  public final String tableIdOrName;

  /** Up to 25 equality conditions. */
  public final List<FieldEqualityFilter> filters;

  /** Optional raw formula supplied by the application. */
  public final String formula;

  /** Requested field names or IDs. */
  public final List<String> fields;

  /** Ordered sort specifications. */
  public final List<RecordSort> sort;

  /** Optional view ID or name. */
  public final String viewIdOrName;

  /** Maximum records, from one to 100. Zero selects 100. */
  public final int pageSize;

  /** Opaque continuation from the preceding page. */
  public final String offset;

  /** Construct the typed Airtable value. */
  @JsonCreator
  public ListRecordsInput(
      @JsonProperty("baseId") String baseId,
      @JsonProperty("tableIdOrName") String tableIdOrName,
      @JsonProperty("filters") List<FieldEqualityFilter> filters,
      @JsonProperty("formula") String formula,
      @JsonProperty("fields") List<String> fields,
      @JsonProperty("sort") List<RecordSort> sort,
      @JsonProperty("viewIdOrName") String viewIdOrName,
      @JsonProperty("pageSize") int pageSize,
      @JsonProperty("offset") String offset) {
    this.baseId = baseId == null ? "" : baseId;
    this.tableIdOrName = tableIdOrName == null ? "" : tableIdOrName;
    this.filters = filters == null ? Collections.emptyList() : filters;
    this.formula = formula == null ? "" : formula;
    this.fields = fields == null ? Collections.emptyList() : fields;
    this.sort = sort == null ? Collections.emptyList() : sort;
    this.viewIdOrName = viewIdOrName == null ? "" : viewIdOrName;
    this.pageSize = pageSize;
    this.offset = offset == null ? "" : offset;
  }
}

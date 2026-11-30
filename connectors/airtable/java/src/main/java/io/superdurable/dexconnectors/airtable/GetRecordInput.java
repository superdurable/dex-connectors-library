// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.airtable;

import com.fasterxml.jackson.annotation.*;
import java.util.*;

/** GetRecordInput selects an Airtable record by base, table, and record ID. */
public final class GetRecordInput {
  /** Selected base ID. */
  public final String baseId;

  /** Selected table ID or literal name. */
  public final String tableIdOrName;

  /** Stable Airtable record ID. */
  public final String recordId;

  /** Construct the typed GetRecordInput value. */
  @JsonCreator
  public GetRecordInput(
      @JsonProperty("baseId") String baseId,
      @JsonProperty("tableIdOrName") String tableIdOrName,
      @JsonProperty("recordId") String recordId) {
    this.baseId = baseId == null ? "" : baseId;
    this.tableIdOrName = tableIdOrName == null ? "" : tableIdOrName;
    this.recordId = recordId == null ? "" : recordId;
  }
}

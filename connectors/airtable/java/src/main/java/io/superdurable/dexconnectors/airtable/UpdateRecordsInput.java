// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.airtable;

import com.fasterxml.jackson.annotation.*;
import java.util.*;

/** Update one to ten distinct records in the same Airtable table. */
public final class UpdateRecordsInput {
  /** Stable Airtable base ID. */
  public final String baseId;

  /** Stable table ID or literal table name. */
  public final String tableIdOrName;

  /** Records and field replacements. */
  public final List<RecordUpdate> records;

  /** Allow Airtable to convert supplied values to the selected field types. */
  public final boolean typecast;

  /** Restore the operation model from Dex JSON. */
  @JsonCreator
  public UpdateRecordsInput(
      @JsonProperty("baseId") String baseId,
      @JsonProperty("tableIdOrName") String tableIdOrName,
      @JsonProperty("records") List<RecordUpdate> records,
      @JsonProperty("typecast") boolean typecast) {
    this.baseId = baseId;
    this.tableIdOrName = tableIdOrName;
    this.records = records;
    this.typecast = typecast;
  }
}

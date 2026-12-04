// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.airtable;

import com.fasterxml.jackson.annotation.*;
import java.util.*;

/** Create or update one to ten records in the same Airtable table. */
public final class UpsertRecordsInput {
  /** Stable Airtable base ID. */
  public final String baseId;

  /** Stable table ID or literal table name. */
  public final String tableIdOrName;

  /** One to three distinct fields whose values identify a record. */
  public final List<String> fieldsToMergeOn;

  /** Records and field replacements. */
  public final List<RecordUpsert> records;

  /** Allow Airtable to convert supplied values to the selected field types. */
  public final boolean typecast;

  /** Restore the operation model from Dex JSON. */
  @JsonCreator
  public UpsertRecordsInput(
      @JsonProperty("baseId") String baseId,
      @JsonProperty("tableIdOrName") String tableIdOrName,
      @JsonProperty("fieldsToMergeOn") List<String> fieldsToMergeOn,
      @JsonProperty("records") List<RecordUpsert> records,
      @JsonProperty("typecast") boolean typecast) {
    this.baseId = baseId;
    this.tableIdOrName = tableIdOrName;
    this.fieldsToMergeOn = fieldsToMergeOn;
    this.records = records;
    this.typecast = typecast;
  }
}

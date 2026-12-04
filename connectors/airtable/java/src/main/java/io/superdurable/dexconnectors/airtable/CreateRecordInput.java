// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.airtable;

import com.fasterxml.jackson.annotation.*;
import com.fasterxml.jackson.databind.JsonNode;
import java.util.*;

/** Append one record. A repeated send after a lost response can create a duplicate. */
public final class CreateRecordInput {
  /** Stable Airtable base ID. */
  public final String baseId;

  /** Stable table ID or literal table name. */
  public final String tableIdOrName;

  /** Field names or IDs mapped to JSON cell values. */
  public final Map<String, JsonNode> fields;

  /** Allow Airtable to convert supplied values to the selected field types. */
  public final boolean typecast;

  /** Restore the operation model from Dex JSON. */
  @JsonCreator
  public CreateRecordInput(
      @JsonProperty("baseId") String baseId,
      @JsonProperty("tableIdOrName") String tableIdOrName,
      @JsonProperty("fields") Map<String, JsonNode> fields,
      @JsonProperty("typecast") boolean typecast) {
    this.baseId = baseId;
    this.tableIdOrName = tableIdOrName;
    this.fields = fields;
    this.typecast = typecast;
  }
}

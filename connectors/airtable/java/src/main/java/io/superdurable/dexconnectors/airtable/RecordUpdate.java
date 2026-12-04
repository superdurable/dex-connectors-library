// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.airtable;

import com.fasterxml.jackson.annotation.*;
import com.fasterxml.jackson.databind.JsonNode;
import java.util.*;

/** Replace selected fields on one existing record. */
public final class RecordUpdate {
  /** Stable Airtable record ID. */
  public final String id;

  /** JSON cell replacements keyed by field name or ID. Use JSON null to clear a field. */
  public final Map<String, JsonNode> fields;

  /** Restore the operation model from Dex JSON. */
  @JsonCreator
  public RecordUpdate(
      @JsonProperty("id") String id, @JsonProperty("fields") Map<String, JsonNode> fields) {
    this.id = id;
    this.fields = fields;
  }
}

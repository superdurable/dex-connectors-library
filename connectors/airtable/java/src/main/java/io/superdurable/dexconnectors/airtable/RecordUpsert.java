// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.airtable;

import com.fasterxml.jackson.annotation.*;
import com.fasterxml.jackson.databind.JsonNode;
import java.util.*;

/** Fields of one record, including every merge key. */
public final class RecordUpsert {
  /** JSON cell replacements keyed by field name or ID. Use JSON null to clear a field. */
  public final Map<String, JsonNode> fields;

  /** Restore the operation model from Dex JSON. */
  @JsonCreator
  public RecordUpsert(@JsonProperty("fields") Map<String, JsonNode> fields) {
    this.fields = fields;
  }
}

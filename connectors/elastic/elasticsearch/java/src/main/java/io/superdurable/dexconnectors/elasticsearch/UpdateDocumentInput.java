// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.elasticsearch;

import com.fasterxml.jackson.annotation.*;
import com.fasterxml.jackson.databind.JsonNode;
import java.util.*;

/** Merges absolute field values into a document. */
public final class UpdateDocumentInput {
  /** Concrete lowercase index name. */
  public final String index;

  /** Stable document ID. */
  public final String documentId;

  /** JSON object of absolute field values to merge. */
  public final JsonNode fields;

  /** Construct the UpdateDocumentInput value. */
  @JsonCreator
  public UpdateDocumentInput(
      @JsonProperty("index") String index,
      @JsonProperty("documentId") String documentId,
      @JsonProperty("fields") JsonNode fields) {
    this.index = index == null ? "" : index;
    this.documentId = documentId == null ? "" : documentId;
    this.fields = fields;
  }

  static UpdateDocumentInput empty() {
    return new UpdateDocumentInput(null, null, null);
  }
}

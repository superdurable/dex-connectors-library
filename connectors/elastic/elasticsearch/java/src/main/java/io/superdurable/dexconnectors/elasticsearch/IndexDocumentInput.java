// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.elasticsearch;

import com.fasterxml.jackson.annotation.*;
import com.fasterxml.jackson.databind.JsonNode;
import java.util.*;

/** Input to the IndexDocument operation. */
public final class IndexDocumentInput {
  /** Concrete lowercase index name. */
  public final String index;

  /** Stable caller-supplied document ID. */
  public final String documentId;

  /** Complete JSON object to store. */
  public final JsonNode source;

  /** Construct the typed IndexDocumentInput value. */
  @JsonCreator
  public IndexDocumentInput(
      @JsonProperty("index") String index,
      @JsonProperty("documentId") String documentId,
      @JsonProperty("source") JsonNode source) {
    this.index = index == null ? "" : index;
    this.documentId = documentId == null ? "" : documentId;
    this.source = source;
  }

  static IndexDocumentInput empty() {
    return new IndexDocumentInput(null, null, null);
  }
}

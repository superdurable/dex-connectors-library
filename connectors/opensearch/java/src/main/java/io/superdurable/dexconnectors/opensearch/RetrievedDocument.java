// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.opensearch;

import com.fasterxml.jackson.annotation.*;
import com.fasterxml.jackson.databind.JsonNode;
import java.util.*;

/** A document retrieved by stable ID. */
public final class RetrievedDocument {
  /** Index that owns the document. */
  public final String index;

  /** ID of the retrieved document. */
  public final String id;

  /** Complete source JSON object returned by OpenSearch. */
  public final JsonNode source;

  /** Positive document version reported by OpenSearch. */
  public final long version;

  /** Construct the typed RetrievedDocument value. */
  @JsonCreator
  public RetrievedDocument(
      @JsonProperty("index") String index,
      @JsonProperty("id") String id,
      @JsonProperty("source") JsonNode source,
      @JsonProperty("version") long version) {
    this.index = index == null ? "" : index;
    this.id = id == null ? "" : id;
    this.source = source;
    this.version = version;
  }

  static RetrievedDocument empty() {
    return new RetrievedDocument(null, null, null, 0);
  }
}

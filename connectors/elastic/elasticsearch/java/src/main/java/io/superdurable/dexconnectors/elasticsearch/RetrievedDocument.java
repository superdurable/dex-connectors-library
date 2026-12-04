// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.elasticsearch;

import com.fasterxml.jackson.annotation.*;
import com.fasterxml.jackson.databind.JsonNode;
import java.util.*;

/** A document retrieved by stable ID. */
public final class RetrievedDocument {
  /** Index that owns the document. */
  public final String index;

  /** ID of the retrieved document. */
  public final String id;

  /** Complete source JSON object returned by Elasticsearch. */
  public final JsonNode source;


  /** Construct the typed RetrievedDocument value. */
  @JsonCreator
  public RetrievedDocument(
      @JsonProperty("index") String index,
      @JsonProperty("id") String id,
      @JsonProperty("source") JsonNode source) {
    this.index = index == null ? "" : index;
    this.id = id == null ? "" : id;
    this.source = source;
  }

  static RetrievedDocument empty() {
    return new RetrievedDocument(null, null, null);
  }
}

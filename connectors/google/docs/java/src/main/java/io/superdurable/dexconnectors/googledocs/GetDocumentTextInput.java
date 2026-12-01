// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT
package io.superdurable.dexconnectors.googledocs;

import com.fasterxml.jackson.annotation.*;

/** Select the first tab of a Google document and its text rendering. */
public final class GetDocumentTextInput {
  /** Drive document ID from the document URL or picker. */
  public final String documentId;

  /** Requested markdown or plainText format. An empty format selects Markdown. */
  @JsonInclude(JsonInclude.Include.NON_EMPTY)
  public final String format;

  /** Construct a document read request. */
  @JsonCreator
  public GetDocumentTextInput(
      @JsonProperty("documentId") String documentId, @JsonProperty("format") String format) {
    this.documentId = documentId == null ? "" : documentId;
    this.format = format == null ? "" : format;
  }
}

// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT
package io.superdurable.dexconnectors.googledocs;

import com.fasterxml.jackson.annotation.*;

/** Google Drive metadata and whether the current attempt found a previous creation. */
public final class CreateDocumentOutput {
  /** Created or recovered document. */
  public final CreatedDocument document;

  /** True when an earlier attempt already created the document. */
  @JsonInclude(JsonInclude.Include.NON_DEFAULT)
  public final boolean isFromEarlierAttempt;

  /** Restore the document and the result of duplicate detection. */
  @JsonCreator
  public CreateDocumentOutput(
      @JsonProperty("document") CreatedDocument document,
      @JsonProperty("isFromEarlierAttempt") boolean earlier) {
    this.document = document;
    this.isFromEarlierAttempt = earlier;
  }
}

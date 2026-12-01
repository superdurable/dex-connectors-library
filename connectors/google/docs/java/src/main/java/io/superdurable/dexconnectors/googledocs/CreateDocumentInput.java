// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT
package io.superdurable.dexconnectors.googledocs;

import com.fasterxml.jackson.annotation.*;

/** Create a Google document in the connected account's Drive. */
public final class CreateDocumentInput {
  /** Nonblank, single-line document title, up to 1024 UTF-8 bytes. */
  public final String title;

  /** Destination folder ID. An empty value selects the My Drive root. */
  @JsonInclude(JsonInclude.Include.NON_EMPTY)
  public final String parentFolderId;

  /** Initial text. An empty value creates a blank document. */
  @JsonInclude(JsonInclude.Include.NON_EMPTY)
  public final String initialText;

  /** Import format, plainText by default or markdown. */
  @JsonInclude(JsonInclude.Include.NON_EMPTY)
  public final String initialTextFormat;

  /** Construct a Drive create request with optional folder, content, and import format. */
  @JsonCreator
  public CreateDocumentInput(
      @JsonProperty("title") String title,
      @JsonProperty("parentFolderId") String parentFolderId,
      @JsonProperty("initialText") String initialText,
      @JsonProperty("initialTextFormat") String initialTextFormat) {
    this.title = title == null ? "" : title;
    this.parentFolderId = parentFolderId == null ? "" : parentFolderId;
    this.initialText = initialText == null ? "" : initialText;
    this.initialTextFormat = initialTextFormat == null ? "" : initialTextFormat;
  }

  void validate(long textLimit) {
    if (DocumentEditBatch.isBlank(title) || title.contains("\n") || title.contains("\u000b"))
      throw new IllegalArgumentException("title must occupy one nonblank line");
    DocumentEditBatch.validateText(title, 1024);
    if (!parentFolderId.isEmpty() && !DocsDocument.DRIVE_ID.matcher(parentFolderId).matches())
      throw new IllegalArgumentException("invalid Drive folder ID");
    if (!initialTextFormat.isEmpty()
        && !"plainText".equals(initialTextFormat)
        && !"markdown".equals(initialTextFormat))
      throw new IllegalArgumentException("invalid initial text format");
    DocumentEditBatch.validateText(initialText, textLimit);
  }
}

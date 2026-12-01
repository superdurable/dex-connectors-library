// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT
package io.superdurable.dexconnectors.googledocs;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

/** Append plain paragraphs to the first tab at a specific Google Docs revision. */
public final class AppendTextInput extends GuardedEditInput {
  /** Document ID selected in Google Drive. */
  public final String documentId;

  /** Revision obtained by a preceding document read or edit. */
  public final String requiredRevisionId;

  /** Nonblank text to append, with paragraphs separated by newlines. */
  public final String text;

  /** Construct the revision-guarded append input. */
  @JsonCreator
  public AppendTextInput(
      @JsonProperty("documentId") String documentId,
      @JsonProperty("requiredRevisionId") String requiredRevisionId,
      @JsonProperty("text") String text) {
    this.documentId = documentId == null ? "" : documentId;
    this.requiredRevisionId = requiredRevisionId == null ? "" : requiredRevisionId;
    this.text = text == null ? "" : text;
  }

  void validate(long maxTextBytes) {
    DocumentEditBatch.validateTarget(documentId, requiredRevisionId);
    if (DocumentEditBatch.isBlank(text))
      throw new IllegalArgumentException("text must not be blank");
    DocumentEditBatch.validateText(text, maxTextBytes);
  }

  boolean isAlreadyApplied(String bodyText) {
    String suffix = text + "\n";
    return bodyText.equals(suffix) || bodyText.endsWith("\n" + suffix);
  }

  @Override
  String documentId() {
    return documentId;
  }

  @Override
  String requiredRevisionId() {
    return requiredRevisionId;
  }

  @Override
  com.fasterxml.jackson.databind.node.ObjectNode batchAtRevision(DocsDocument doc, String text) {
    return DocumentEditBatch.appendAtRevision(doc, text, this);
  }
}

// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT
package io.superdurable.dexconnectors.googledocs;

import com.fasterxml.jackson.databind.node.*;
import java.nio.charset.StandardCharsets;

final class DocumentEditBatch {
  private static final JsonNodeFactory JSON = JsonNodeFactory.instance;

  static ObjectNode appendAtRevision(
      DocsDocument document, String bodyText, AppendTextInput input) {
    ObjectNode batch = guardedBatch(document, input.requiredRevisionId);
    long insertionIndex = document.bodyEndIndex() - 1;
    String separator = "\n".equals(bodyText) ? "" : "\n";
    insertPlainParagraphs(
        batch.withArray("requests"), document.tabId, insertionIndex, separator, input.text);
    return batch;
  }

  static ObjectNode replaceWholeBodyAtRevision(
      DocsDocument document, String revisionId, String text) {
    ObjectNode batch = guardedBatch(document, revisionId);
    ArrayNode requests = batch.withArray("requests");
    long start = document.bodyStartIndex(), end = document.bodyEndIndex() - 1;
    if (end > start)
      requests
          .addObject()
          .putObject("deleteContentRange")
          .set("range", range(document.tabId, start, end));
    if (!text.isEmpty()) insertPlainParagraphs(requests, document.tabId, start, "", text);
    return batch;
  }

  static ObjectNode guardedBatch(DocsDocument document, String requiredRevisionId) {
    if (requiredRevisionId.isEmpty() || !requiredRevisionId.equals(document.revisionId))
      throw new IllegalArgumentException("document revision changed");
    ObjectNode batch = JSON.objectNode();
    batch.putArray("requests");
    batch.putObject("writeControl").put("requiredRevisionId", requiredRevisionId);
    return batch;
  }

  private static void insertPlainParagraphs(
      ArrayNode requests, String tabId, long index, String separator, String text) {
    ObjectNode insert = requests.addObject().putObject("insertText").put("text", separator + text);
    insert.putObject("location").put("index", index).put("tabId", tabId);
    long start = Math.addExact(index, separator.length());
    ObjectNode written = range(tabId, start, Math.addExact(start, text.length()));
    requests.addObject().putObject("deleteParagraphBullets").set("range", written);
    ObjectNode paragraph =
        requests.addObject().putObject("updateParagraphStyle").put("fields", "*");
    paragraph.set("range", written);
    paragraph.putObject("paragraphStyle").put("namedStyleType", "NORMAL_TEXT");
    ObjectNode style = requests.addObject().putObject("updateTextStyle").put("fields", "*");
    style.set("range", written);
    style.putObject("textStyle");
  }

  private static ObjectNode range(String tabId, long start, long end) {
    return JSON.objectNode().put("startIndex", start).put("endIndex", end).put("tabId", tabId);
  }

  static void validateTarget(String documentId, String revisionId) {
    if (!DocsDocument.DRIVE_ID.matcher(documentId).matches())
      throw new IllegalArgumentException("invalid document ID");
    if (revisionId.isEmpty()
        || revisionId.getBytes(StandardCharsets.UTF_8).length > 1024
        || !revisionId.codePoints().allMatch(DocumentEditBatch::isRevisionCharacter))
      throw new IllegalArgumentException("invalid required revision ID");
  }

  private static boolean isRevisionCharacter(int code) {
    int category = Character.getType(code);
    return category != Character.UNASSIGNED
        && category != Character.FORMAT
        && category != Character.CONTROL
        && category != Character.PRIVATE_USE
        && category != Character.SURROGATE
        && !Character.isSpaceChar(code);
  }

  static boolean isBlank(String text) {
    return text.codePoints()
        .allMatch(code -> code >= 9 && code <= 13 || code == 0x85 || Character.isSpaceChar(code));
  }

  static void validateText(String text, long maxBytes) {
    if (text.getBytes(StandardCharsets.UTF_8).length > maxBytes)
      throw new IllegalArgumentException("text exceeds the configured text limit");
    if (text.codePoints()
        .anyMatch(
            code ->
                code <= 8
                    || code >= 12 && code <= 31
                    || code >= 0xd800 && code <= 0xdfff
                    || code >= 0xe000 && code <= 0xf8ff))
      throw new IllegalArgumentException("text contains a character Google Docs cannot preserve");
  }
}

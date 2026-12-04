// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT
package io.superdurable.dexconnectors.googledocs;

import com.fasterxml.jackson.annotation.*;
import com.fasterxml.jackson.databind.node.*;
import java.nio.charset.StandardCharsets;
import java.util.*;

/** Replace the entire first tab or a set of case-sensitive placeholders at one revision. */
public final class ReplaceDocumentTextInput extends GuardedEditInput {
  /** Google Drive document ID. */
  public final String documentId;

  /** Revision at which Google may apply the edit. */
  public final String requiredRevisionId;

  /** Either wholeBody or placeholders. */
  public final String target;

  /** New whole-body text. An empty value clears the body. */
  @JsonInclude(JsonInclude.Include.NON_EMPTY)
  public final String text;

  /** Ordered substitutions when target is placeholders. */
  @JsonInclude(JsonInclude.Include.NON_EMPTY)
  public final List<Placeholder> placeholders;

  /** One literal substring and the text that replaces every occurrence. */
  public static final class Placeholder {
    /** Case-sensitive nonblank substring to find in the first tab. */
    public final String placeholder;

    /** Replacement value. An empty string removes the placeholder. */
    public final String text;

    /** Construct one substitution. */
    @JsonCreator
    public Placeholder(
        @JsonProperty("placeholder") String placeholder, @JsonProperty("text") String text) {
      this.placeholder = placeholder == null ? "" : placeholder;
      this.text = text == null ? "" : text;
    }
  }

  /** Construct a revision-guarded body or placeholder replacement. */
  @JsonCreator
  public ReplaceDocumentTextInput(
      @JsonProperty("documentId") String documentId,
      @JsonProperty("requiredRevisionId") String revision,
      @JsonProperty("target") String target,
      @JsonProperty("text") String text,
      @JsonProperty("placeholders") List<Placeholder> placeholders) {
    this.documentId = documentId == null ? "" : documentId;
    requiredRevisionId = revision == null ? "" : revision;
    this.target = target == null ? "" : target;
    this.text = text == null ? "" : text;
    this.placeholders =
        placeholders == null
            ? Collections.emptyList()
            : Collections.unmodifiableList(new ArrayList<>(placeholders));
  }

  void validate(long maxBytes) {
    DocumentEditBatch.validateTarget(documentId, requiredRevisionId);
    if ("wholeBody".equals(target)) {
      if (!placeholders.isEmpty())
        throw new IllegalArgumentException("wholeBody cannot include placeholders");
      DocumentEditBatch.validateText(text, maxBytes);
      return;
    }
    if (!"placeholders".equals(target)
        || !text.isEmpty()
        || placeholders.isEmpty()
        || placeholders.size() > 50
        || placeholders.contains(null))
      throw new IllegalArgumentException("invalid placeholder replacement input");
    long remaining = maxBytes;
    for (Placeholder item : placeholders) {
      if (DocumentEditBatch.isBlank(item.placeholder)
          || item.placeholder.contains("\n")
          || item.placeholder.contains("\u000b"))
        throw new IllegalArgumentException("placeholder must occupy one line");
      DocumentEditBatch.validateText(item.placeholder, 256);
      DocumentEditBatch.validateText(item.text, remaining);
      remaining -= item.text.getBytes(StandardCharsets.UTF_8).length;
      for (Placeholder other : placeholders) {
        if (item.text.contains(other.placeholder))
          throw new IllegalArgumentException("replacement contains a requested placeholder");
      }
    }
    for (int index = 0; index < placeholders.size(); index++) {
      for (int other = 0; other < placeholders.size(); other++) {
        if (index != other
            && placeholders.get(other).placeholder.contains(placeholders.get(index).placeholder))
          throw new IllegalArgumentException("requested placeholders overlap");
      }
    }
  }

  boolean isAlreadyApplied(String bodyText) {
    if ("wholeBody".equals(target)) return bodyText.equals(text + "\n");
    for (Placeholder item : placeholders)
      if (bodyText.contains(item.placeholder) || !bodyText.contains(item.text)) return false;
    return true;
  }

  List<String> missingPlaceholders(String bodyText) {
    List<String> missing = new ArrayList<>();
    for (Placeholder item : placeholders)
      if (!bodyText.contains(item.placeholder)) missing.add(item.placeholder);
    return missing;
  }

  ObjectNode batchAtRevision(DocsDocument document, String bodyText) {
    if ("wholeBody".equals(target))
      return DocumentEditBatch.replaceWholeBodyAtRevision(document, requiredRevisionId, text);
    if (!missingPlaceholders(bodyText).isEmpty())
      throw new IllegalArgumentException("a requested placeholder is missing");
    ObjectNode batch = DocumentEditBatch.guardedBatch(document, requiredRevisionId);
    ArrayNode requests = batch.withArray("requests");
    for (Placeholder item : placeholders) {
      ObjectNode replace =
          requests.addObject().putObject("replaceAllText").put("replaceText", item.text);
      replace.putObject("containsText").put("text", item.placeholder).put("matchCase", true);
      replace.putObject("tabsCriteria").putArray("tabIds").add(document.tabId);
    }
    return batch;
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
  List<DocumentEditOutput.Replacement> replacementCounts(
      com.fasterxml.jackson.databind.JsonNode replies) {
    if (replies.size() == 0) return Collections.emptyList();
    List<DocumentEditOutput.Replacement> counts = new ArrayList<>();
    for (int index = 0; index < placeholders.size(); index++)
      counts.add(
          new DocumentEditOutput.Replacement(
              placeholders.get(index).placeholder,
              replies.path(index).path("replaceAllText").path("occurrencesChanged").asLong()));
    return counts;
  }
}

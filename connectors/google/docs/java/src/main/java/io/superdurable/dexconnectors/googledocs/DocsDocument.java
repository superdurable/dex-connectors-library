// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT
package io.superdurable.dexconnectors.googledocs;

import static com.fasterxml.jackson.databind.node.JsonNodeType.*;

import com.fasterxml.jackson.databind.*;
import com.fasterxml.jackson.databind.node.JsonNodeType;
import java.io.IOException;
import java.util.regex.Pattern;

final class DocsDocument {
  private static final ObjectMapper JSON =
      new ObjectMapper().enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS);
  static final Pattern DRIVE_ID = Pattern.compile("[A-Za-z0-9_-]{1,256}");
  private static final Pattern TAB_ID = Pattern.compile("[A-Za-z0-9_.-]{1,256}");
  final String documentId, title, revisionId;
  final JsonNode firstTab;
  final boolean hasOtherTabs;

  private DocsDocument(JsonNode document, JsonNode tab) {
    documentId = document.path("documentId").asText("");
    title = document.path("title").asText("");
    revisionId = document.path("revisionId").asText("");
    firstTab = tab.path("documentTab");
    hasOtherTabs = document.path("tabs").size() > 1 || tab.path("childTabs").size() > 0;
  }

  static DocsDocument decode(byte[] body) throws IOException {
    JsonNode document = JSON.readTree(body);
    if (document == null || !document.isObject()) throw invalidDocument();
    fields(document, STRING, "documentId", "title", "revisionId");
    if (!DRIVE_ID.matcher(document.path("documentId").asText("")).matches())
      throw invalidDocument();
    fields(document, ARRAY, "tabs");
    JsonNode tabs = document.path("tabs");
    for (JsonNode tab : tabs) validateTab(tab);
    JsonNode first = tabs.path(0);
    if (!TAB_ID.matcher(first.path("tabProperties").path("tabId").asText("")).matches())
      throw invalidDocument();
    JsonNode content = first.path("documentTab").path("body").path("content");
    JsonNode last = content.path(content.size() - 1);
    if (!last.path("paragraph").isObject() || last.path("endIndex").asLong() < 2)
      throw invalidDocument();
    return new DocsDocument(document, first);
  }

  private static void validateTab(JsonNode tab) throws IOException {
    fields(tab, OBJECT, "tabProperties", "documentTab");
    fields(tab.path("tabProperties"), STRING, "tabId");
    fields(tab, ARRAY, "childTabs");
    for (JsonNode child : tab.path("childTabs")) validateTab(child);
    JsonNode doc = tab.path("documentTab");
    fields(doc, OBJECT, "body", "lists");
    validateContent(doc.path("body"));
    for (JsonNode list : doc.path("lists")) {
      fields(list, OBJECT, "listProperties");
      JsonNode props = list.path("listProperties");
      fields(props, ARRAY, "nestingLevels");
      for (JsonNode level : props.path("nestingLevels"))
        fields(level, STRING, "glyphType", "glyphSymbol");
    }
  }

  private static void validateContent(JsonNode container) throws IOException {
    fields(container, ARRAY, "content");
    for (JsonNode element : container.path("content")) {
      fields(element, NUMBER, "startIndex", "endIndex");
      fields(element, OBJECT, "paragraph", "table", "tableOfContents");
      JsonNode paragraph = element.path("paragraph");
      fields(paragraph, OBJECT, "paragraphStyle", "bullet");
      fields(paragraph.path("paragraphStyle"), STRING, "namedStyleType");
      fields(paragraph.path("bullet"), NUMBER, "nestingLevel");
      fields(paragraph.path("bullet"), STRING, "listId");
      fields(paragraph, ARRAY, "elements");
      for (JsonNode part : paragraph.path("elements")) validateInline(part);
      JsonNode table = element.path("table");
      fields(table, ARRAY, "tableRows");
      for (JsonNode row : table.path("tableRows")) {
        fields(row, ARRAY, "tableCells");
        for (JsonNode cell : row.path("tableCells")) validateContent(cell);
      }
      if (element.hasNonNull("tableOfContents")) validateContent(element.path("tableOfContents"));
    }
  }

  private static void validateInline(JsonNode part) throws IOException {
    fields(part, OBJECT, "textRun", "footnoteReference", "person", "richLink", "dateElement");
    fields(part.path("textRun"), STRING, "content");
    fields(part.path("footnoteReference"), STRING, "footnoteNumber");
    fields(part.path("person"), OBJECT, "personProperties");
    fields(part.path("person").path("personProperties"), STRING, "name", "email");
    fields(part.path("richLink"), OBJECT, "richLinkProperties");
    fields(part.path("richLink").path("richLinkProperties"), STRING, "title", "uri");
    fields(part.path("dateElement"), OBJECT, "dateElementProperties");
    fields(part.path("dateElement").path("dateElementProperties"), STRING, "displayText");
  }

  private static void fields(JsonNode object, JsonNodeType type, String... names)
      throws IOException {
    if (object.isNull() || object.isMissingNode()) return;
    if (!object.isObject()) throw invalidDocument();
    for (String name : names) {
      JsonNode value = object.get(name);
      if (value == null || value.isNull()) continue;
      if (value.getNodeType() != type
          || type == NUMBER && !(value.isIntegralNumber() && value.canConvertToLong()))
        throw invalidDocument();
    }
  }

  private static IOException invalidDocument() {
    return new IOException("provider returned an invalid document");
  }
}
